"""The native compiler: Trawl -> C -> machine code.

Each Trawl word becomes one C function `long w(long sp)` that works on a shared stack.
Inside a straight run of words the compiler keeps the top of the stack in C variables
instead of memory, so `dup * 1 +` turns into a few register operations. Numbers are
62-bit machine words that switch to exact big numbers on overflow (trawl_rt.h), so the
native build prints exactly what the reference interpreter prints.

Every loop is written out twice. The fast copy assumes every number is small, so `+` is one
add with an overflow check and `<` is one compare, with no "is this a big number?" test; it
keeps the loop's seabed cells and the stack numbers under its flag in C variables, and skips
garbage collection when nothing in the loop can make a big number. The safe copy is the
plain code. The moment the fast copy meets something it can't promise (an overflow, a big
number read from memory), it jumps to the same spot in the safe copy, which carries on with
the same variables, so the output is the same either way. Tests build with
TRAWL_BAIL_EVERY to force that jump all over every loop (tests/test_trawl.py, "handover").
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

from .lang import (Def, If, Loop, Num, PearlDecl, Sweep, Text, TrawlError, Word,
                   BUILTINS, YOURS_WINS, hint_options, shown, where)

RUNTIME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runtime")
SMALL_MIN, SMALL_MAX = -(1 << 62), (1 << 62) - 1
DIRECT_LO, DIRECT_HI = -65535, (1 << 22)  # constant seabed addresses reached without a lookup

BINOPS = {"+": "v_add", "-": "v_sub", "*": "v_mul", "/": "v_div", "%": "v_mod",
          "=": "v_eq", "<": "v_lt", ">": "v_gt"}
# words that never make a big number out of small ones (the fast copy of a loop full of them needs no garbage collection)
QUIET = set(BINOPS) | {"dup", "drop", "swap", "over", "rot", "depth", "dig", "bury", "emit", ".", "hush", "worlds"}
# the same words in a loop's fast copy, where both numbers are known to be small (see Fn.op)
FAST = {"+": "if (FB(__builtin_add_overflow({a}, {b}, &{r}))) BAIL_BEFORE;",
        "-": "if (FB(__builtin_sub_overflow({a}, {b}, &{r}))) BAIL_BEFORE;",
        "*": "if (FB(__builtin_mul_overflow(SMALLN({a}), {b}, &{r}))) BAIL_BEFORE;",
        "/": "if (FB(f_div({a}, {b}, &{r}))) BAIL_BEFORE;",
        "%": "if (FB(f_mod({a}, {b}, &{r}))) BAIL_BEFORE;",
        "=": "{r} = {a} == {b} ? VTRUE : VFALSE;",
        "<": "{r} = {a} < {b} ? VTRUE : VFALSE;",
        ">": "{r} = {a} > {b} ? VTRUE : VFALSE;"}


def fold(op, a, b):
    """Constant-fold an arithmetic word; None when it must wait for run time (division by zero)."""
    if op == "+": return a + b
    if op == "-": return a - b
    if op == "*": return a * b
    if op in "/%" and b == 0: return None
    if op == "/": return a // b
    if op == "%": return a % b
    if op == "=": return int(a == b)
    if op == "<": return int(a < b)
    return int(a > b)


def c_string(s):
    out = []
    for byte in s.encode("utf-8"):
        ch = chr(byte)
        if ch in '"\\?':
            out.append("\\" + ch)
        elif 32 <= byte < 127:
            out.append(ch)
        else:
            out.append("\\%03o" % byte)
    return '"' + "".join(out) + '"'


def c_name(word):
    return "".join(c if c.isalnum() else "_" for c in word)[:40]


class Item:
    __slots__ = ("expr", "const", "slot")

    def __init__(self, expr, const=None, slot=None):
        self.expr, self.const, self.slot = expr, const, slot


class Fn:
    """Code for one C function, with the cached top of the stack.

    Two speed tricks live here:
      - the top of the stack stays in C variables until something needs memory
      - inside loops, seabed cells at fixed addresses (the usual Trawl variables,
        like `-7 dig`) live in C variables too; they are written back before anything
        that could look at the seabed (a call, echo, .bed, a computed address that
        lands on them) and read again after anything that could change it
      - each loop gets a fast copy and a safe copy (see the module notes and `op`)
    """

    def __init__(self, gen):
        self.gen, self.lines, self.pad, self.vs, self.under, self.nt = gen, [], "  ", [], 0, 0
        self.known = 0  # numbers surely on the memory stack below the cached ones
        self.loops = []  # ids of the loops we are inside, outermost first
        self.decls = []  # every C variable, declared once at the top so the two copies of a loop share them
        # What the innermost loop's fast copy knows about the memory stack in this pass: `rel` is sp
        # minus sp at the top of the pass (None: not known), `mem` maps a position (from the top of the
        # pass) to the number written there. The numbers under the flag at the top of a pass are kept
        # in variables (ls<loop>_<j>) from pass to pass, so a loop that works on the stack reads none of
        # it back from memory. Memory is still written: the safe copy reads it.
        self.cl, self.rel, self.mem = None, None, {}
        self.dirty = set()  # positions written in this pass (their number may be unknown after an if)

    def emit(self, line):
        self.lines.append(self.pad + line)

    def mark(self, kind, arg):
        self.lines.append((kind, arg, self.pad))

    def name(self):
        self.nt += 1
        name = f"t{self.nt}"
        self.decls.append(name)
        return name

    def temp(self, expr):
        name = self.name()
        self.emit(f"{name} = {expr};")
        return Item(name)

    # -- the fast copy of a loop. Inside a loop, code is written once and printed twice (see
    # Gen.render): a fast copy, where every number is known to be small so `+` and `<` skip the
    # big-number checks, and the safe copy, the same code as always. When the fast copy meets
    # something it can't promise (an overflow, a big number read back from memory), it jumps to
    # the same spot in the safe copy, which carries on with the same variables.
    def capture(self, emit):
        saved, self.lines = self.lines, []
        try:
            emit()
            return self.lines
        finally:
            self.lines = saved

    def op(self, safe, fast):
        """Code that differs between the copies. In `fast`, BAIL_BEFORE jumps to the safe copy just
        before this code (to do it again, safely), BAIL_AFTER just after it."""
        self.gen.nops += 1
        self.lines.append(("op", self.gen.nops, safe, fast))

    def alloc(self):
        """Something here may make big numbers (garbage to collect), so these loops keep polling for it."""
        self.gen.allocs.update(self.loops)

    def vtemp(self, expr, alloc=True):
        """A temporary that may hold a big number: the fast copy checks it."""
        if alloc:
            self.alloc()
        if not self.loops:
            return self.temp(expr)
        name = self.name()
        self.op([f"{self.pad}{name} = {expr};"],
                [f"{self.pad}{name} = {expr};", f"{self.pad}if (FB({name} & 1)) BAIL_AFTER;"])
        return Item(name)

    def vassign(self, name, expr, big=True):
        if not self.loops or not big:
            self.emit(f"{name} = {expr};")
        else:
            self.op([f"{self.pad}{name} = {expr};"],
                    [f"{self.pad}{name} = {expr};", f"{self.pad}if (FB({name} & 1)) BAIL_AFTER;"])

    def push(self, item):
        self.vs.append(item)

    def const(self, n):
        return Item(self.gen.literal(n), const=n)

    def pop(self, word, want):
        if self.vs:
            return self.vs.pop()
        self.under += 1
        k = self.under
        check = [f"{self.pad}if (UNLIKELY(sp < {k})) rt_underflow({c_string(word)}, {want});"] if k > self.known else []
        at = None if self.cl is None or self.rel is None else self.rel - k
        if at is not None and at in self.mem:  # written earlier in this pass: no need to read it back
            m = self.mem[at]
            return Item(m.expr, m.const, -k)
        if not self.loops:
            self.lines += check
            it = self.temp(f"S[sp - {k}]")
        else:
            name = self.name()
            load = check + [f"{self.pad}{name} = S[sp - {k}];"]
            fast = load + [f"{self.pad}if (FB({name} & 1)) BAIL_AFTER;"]
            if at is not None and at <= -2 and at not in self.dirty:  # under the flag at the top of the pass: kept in a variable
                j = -1 - at
                self.gen.cache_r[self.cl] = max(self.gen.cache_r.get(self.cl, 0), j)
                self.gen.nops += 1
                self.lines.append(("cpop", self.gen.nops, self.cl, load, [f"{self.pad}{name} = ls{self.cl}_{j};"], fast))
            else:
                self.op(load, fast)
            it = Item(name)
        it.slot = -k
        return it

    def clobber(self):
        """Something wrote the memory stack behind our back (a call, fold): forget what we knew."""
        if self.cl is not None:
            self.gen.cache_bad.add(self.cl)
        self.mem, self.rel = {}, None

    def depth_expr(self):
        d = len(self.vs) - self.under
        return f"MKV(sp + {d})" if d >= 0 else f"MKV(sp - {-d})"

    def flush(self, extra=0):
        n, u = len(self.vs), self.under
        if n + extra > u:
            self.emit(f"ENSURE(sp + {n + extra - u});")
        track = self.cl is not None and self.rel is not None
        for i, it in enumerate(self.vs):
            rel = i - u
            if track:
                if it.const is not None and not SMALL_MIN <= it.const <= SMALL_MAX:
                    # a big constant: the fast copy must read it back and hand over, never carry it
                    self.mem.pop(self.rel + rel, None)
                    self.dirty.add(self.rel + rel)
                else:
                    self.mem[self.rel + rel] = Item(it.expr, it.const)
            if it.slot == rel:
                continue
            if track:
                self.dirty.add(self.rel + rel)
            self.emit(f"S[sp {'+' if rel >= 0 else '-'} {abs(rel)}] = {it.expr};")
        if track:
            for x in range(extra):  # counted, not written: whatever we knew there is old
                self.mem.pop(self.rel + n - u + x, None)
                self.dirty.add(self.rel + n - u + x)
            self.rel += n + extra - u
        if n + extra != u:
            self.emit(f"sp += {n + extra - u};")
        self.known = max(self.known, u) - u + n + extra
        self.vs, self.under = [], 0

    def open(self, line):
        self.emit(line)
        self.pad += "  "

    def close(self, line="}"):
        self.pad = self.pad[:-2]
        self.emit(line)

    # -- seabed cells at fixed addresses
    def cell_name(self, c):
        L = self.loops[0]
        cells = self.gen.loop_cells[L]
        if c not in cells:
            cells[c] = f"c{L}_{len(cells)}"
        self.gen.promoted.add(c)
        return cells[c]

    def dig_const(self, c):
        if not self.loops:
            return self.temp(f"bed[{c} + BED_OFF]")
        return self.temp(self.cell_name(c))

    def bury_const(self, c, v):
        if not self.loops:
            self.emit(f"bed[{c} + BED_OFF] = {v};")
            return
        name = self.cell_name(c)
        self.gen.loop_written[self.loops[0]].add(c)
        self.emit(f"{name} = {v};")

    def spill(self):
        if self.loops:
            self.mark("spill", self.loops[0])

    def reload(self, check=True):
        """Read the seabed cells back after something that may have changed them. The fast copy
        checks that they are still small (check=False: only a small number can have been written)."""
        if self.loops:
            self.gen.nops += 1
            self.lines.append(("reload", self.loops[0], self.pad, self.gen.nops if check else 0))

    def guard(self, addr):
        return f"UNLIKELY((uint64_t)({addr} - MKV(@@GLO@@)) <= (uint64_t)(MKV(@@GHI@@) - MKV(@@GLO@@)))"


class Gen:
    def __init__(self, prog, file="<program>", fast_copies=True):
        self.prog, self.file, self.fast_copies = prog, file, fast_copies
        self.consts, self.const_index = [], {}
        self.direct = set()
        self.by_name = {}
        for i, d in enumerate(prog.defs):
            self.by_name.setdefault(d.name, []).append(i)
        self.def_index = {id(d): i for i, d in enumerate(prog.defs)}
        # Words defined more than once with different bodies. The interpreter calls whichever
        # meaning is in force when the call happens, so the compiled code keeps a "current
        # meaning" number for each of them, set where each definition is reached.
        self.varied = {name for name, idxs in self.by_name.items()
                       if len({self.shape(prog.defs[i].body) for i in idxs}) > 1}
        self.pearl_ids = {}
        self.worlds = False
        self.def_seen = 0
        self.sure, self.cond = set(), 0  # names surely defined by now at the top level; inside an if/loop?
        self.nloops = 0
        self.loop_cells, self.loop_written = {}, {}
        self.promoted = set()
        self.nops = 0
        self.allocs = set()  # loops whose fast copy may make big numbers
        self.cache_bad, self.cache_r = set(), {}  # loops that can't keep stack numbers in variables; how deep they reach

    # -- values
    def literal(self, n):
        if SMALL_MIN <= n <= SMALL_MAX:
            v = 2 * n
            return "((V)(-9223372036854775807LL - 1))" if v == -(1 << 63) else f"((V){v}LL)"
        if n not in self.const_index:
            self.const_index[n] = len(self.consts)
            self.consts.append(n)
        return f"K[{self.const_index[n]}]"

    def shape(self, body):
        out = []
        for n in body:
            if isinstance(n, Word):
                out.append(n.name + "@" + where(n.tok))  # where it is matters: an unknown word's error names its line
            elif isinstance(n, Num):
                out.append(str(n.value))
            elif isinstance(n, Text):
                out.append("\x00." + n.text + "\x00")  # never the same as a word's name
            elif isinstance(n, Loop):
                out.append("\x00[ " + self.shape(n.body) + " \x00]")  # never the same as a word like `[x]`
            elif isinstance(n, If):
                out.append("\x00if( " + self.shape(n.then) + " \x00| " + (self.shape(n.other) if n.other is not None else "") + " \x00)")
            elif isinstance(n, Def):
                out.append("\x00: " + n.name + " \x00( " + self.shape(n.body) + " \x00)")
            elif isinstance(n, PearlDecl):
                out.append("\x00pearl " + n.name)
            elif isinstance(n, Sweep):
                out.append("\x00sweep " + n.name + "@" + where(n.tok))
        return " ".join(out)

    def fn_name(self, i):
        return f"w{i}_{c_name(self.prog.defs[i].name)}"

    # -- which words are copied into their callers instead of called
    def plan_inlining(self):
        n = len(self.prog.defs)
        calls = [set() for _ in range(n)]
        plain = [True] * n

        def walk(body, i):
            size = 0
            for node in body:
                size += 1
                if isinstance(node, (Word, Sweep)):
                    calls[i].update(self.meanings(node.name))
                elif isinstance(node, Loop):
                    size += walk(node.body, i)
                elif isinstance(node, If):
                    size += walk(node.then, i) + (walk(node.other, i) if node.other else 0)
                elif isinstance(node, (Def, PearlDecl)):
                    plain[i] = False
            return size

        sizes = [walk(d.body, i) for i, d in enumerate(self.prog.defs)]

        def reaches(start):
            seen, todo = set(), list(calls[start])
            while todo:
                j = todo.pop()
                if j == start:
                    return True
                if j not in seen:
                    seen.add(j)
                    todo += calls[j]
            return False

        self.inline = [False] * n
        total = {}

        def expanded(i, depth=0):
            if i in total:
                return total[i]
            t = sizes[i] + sum(expanded(j, depth + 1) for j in calls[i] if self.inline[j])
            total[i] = t
            return t

        order = sorted(range(n), key=lambda i: len(calls[i]))
        for _ in range(3):  # leaves first, then words built from them
            for i in order:
                if self.inline[i] or not plain[i] or self.prog.defs[i].name in self.varied or self.prog.defs[i].name in YOURS_WINS or self.prog.defs[i].name in self.pearl_names or self.prog.defs[i].name in self.sweep_names or reaches(i):
                    continue
                total.clear()
                if expanded(i) <= 80:
                    self.inline[i] = True

    def reachable(self):
        """Definitions the program can actually reach; unused library words are skipped."""
        seen, todo = set(), []

        def walk(body, at, top):
            for n in body:
                if isinstance(n, Def) and top:
                    at += 1
                elif isinstance(n, (Word, Sweep)):
                    for j in self.meanings(n.name):  # any meaning may be the one in force
                        if j not in seen:
                            seen.add(j)
                            todo.append(j)
                elif isinstance(n, Loop):
                    at = walk(n.body, at, top)
                elif isinstance(n, If):
                    at = walk(n.then, at, top)
                    if n.other:
                        at = walk(n.other, at, top)
            return at

        walk(self.prog.body, 0, True)
        while todo:
            j = todo.pop()
            walk(self.prog.defs[j].body, j + 1, False)
        return seen

    # -- code
    def body(self, f, nodes, at, top_level):
        for node in nodes:
            k = type(node)
            if k is Num:
                f.push(f.const(node.value))
            elif k is Text:
                f.emit(f"rt_out({c_string(node.text)}, {len(node.text.encode('utf-8'))});")  # the length, not strlen: text may hold a NUL
            elif k is Def:
                if top_level:
                    self.def_seen += 1
                    if not self.cond and node.name not in self.varied:
                        self.sure.add(node.name)
                f.emit(f"{self.state(node.name)} = {self.def_index[id(node)]};")
            elif k is PearlDecl:
                msg = c_string(f"{where(node.tok)}: `pearl {shown(node.name)}`: nobody in the sea knows the word `{shown(node.name)}` yet")
                if node.name not in self.by_name:
                    f.flush()
                    f.emit(f'rt_die("%s", {msg});')
                else:
                    if node.name not in self.sure:
                        f.flush()
                        f.emit(f'if ({self.state(node.name)} < 0) rt_die("%s", {msg});')
                    pid = self.pearl_ids.setdefault(node.name, len(self.pearl_ids))
                    f.emit(f"shells[{pid}].on = 1;")
            elif k is If or k is Loop:
                self.cond += 1  # a definition in here may or may not run
                try:
                    (self.if_ if k is If else self.loop)(f, node, at, top_level)
                finally:
                    self.cond -= 1
            elif k is Word:
                self.word(f, node, self.at(at, top_level), top_level)
            elif k is Sweep:
                self.sweep(f, node, self.at(at, top_level), top_level)

    def at(self, at, top_level):
        return self.def_seen if top_level else at

    def if_(self, f, node, at, top_level):
        cond = f.pop("if", 1)
        if cond.const is not None:
            chosen = node.then if cond.const else node.other
            f.flush()
            if chosen:
                f.open("{")
                self.body(f, chosen, self.at(at, top_level), top_level)
                f.flush()
                f.close()
            return
        f.flush()
        known, rel0, mem0, dirty0 = f.known, f.rel, dict(f.mem), set(f.dirty)
        f.open(f"if ({cond.expr} != 0) {{")
        self.body(f, node.then, self.at(at, top_level), top_level)
        f.flush()
        k1, r1, m1, d1 = f.known, f.rel, f.mem, f.dirty
        k2, r2, m2, d2 = known, rel0, mem0, dirty0
        if node.other is not None:
            f.close("} else {")
            f.pad += "  "
            f.known, f.rel, f.mem, f.dirty = known, rel0, dict(mem0), set(dirty0)
            self.body(f, node.other, self.at(at, top_level), top_level)
            f.flush()
            k2, r2, m2, d2 = f.known, f.rel, f.mem, f.dirty
        f.close()
        f.known = min(k1, k2)
        # after the if, only what both ways agree on is known
        f.rel = r1 if r1 == r2 else None
        f.mem = {p: v for p, v in m1.items() if f.rel is not None and p in m2 and m2[p].expr == v.expr}
        f.dirty = d1 | d2

    def loop(self, f, node, at, top_level):
        # The loop's flag (the top of the stack) lives in a C variable between passes,
        # so `cond [ drop ... cond ]` never stores the flag just to read it back.
        f.flush()
        self.nloops += 1
        L = self.nloops
        outer = not f.loops
        if outer:
            self.loop_cells[L], self.loop_written[L] = {}, set()
            f.mark("pre", L)
            f.mark("copies", L)
        f.loops.append(L)
        if f.cl is not None:
            self.cache_bad.add(f.cl)  # a loop inside: the outer loop's pass no longer knows its stack
        f.cl, f.rel, f.mem, f.dirty = L, 0, {}, set()
        self.nops += 1
        f.lines.append(("centry", L, f.pad, self.nops))
        lf = f"lf{L}"
        f.decls.append(lf)
        f.vassign(lf, "sp > 0 ? S[sp - 1] : 0")
        f.open(f"while ({lf} != 0) {{")
        def poll():
            f.open("if (UNLIKELY(gc_due)) {")
            f.emit(f"S[sp - 1] = {lf};")
            f.spill()
            f.emit("gc_run(sp);")
            f.close()
        f.lines.append(("gc", L, f.capture(poll)))  # the fast copy skips it if nothing in the loop can make garbage
        # the flag's memory slot is counted in sp but may not be written yet
        f.vs, f.under, f.known = [Item(lf)], 1, 1
        self.body(f, node.body, self.at(at, top_level), top_level)
        if f.vs:
            top = f.vs.pop()
            f.flush(extra=1)  # the flag's slot is counted but not written
            self.refresh(f, L)
            f.vassign(lf, top.expr, big=top.const is not None and not SMALL_MIN <= top.const <= SMALL_MAX)
        else:
            f.flush()
            self.refresh(f, L)
            f.vassign(lf, "sp > 0 ? S[sp - 1] : 0")
        f.close()
        f.emit(f"if (sp > 0) S[sp - 1] = {lf};")
        f.loops.pop()
        f.cl, f.rel, f.mem = None, None, {}
        if outer:
            f.mark("end", L)
            f.mark("post", L)
        f.known = 0

    def refresh(self, f, L):
        """End of a pass: the numbers now under the flag go into the loop's variables for the next pass."""
        if f.cl == L and f.rel == 0:
            self.nops += 1
            f.lines.append(("crefresh", L, f.pad, dict(f.mem), set(f.dirty), self.nops))
        else:
            self.cache_bad.add(L)  # the pass moved the stack by an unknown amount

    def call(self, f, node, target):
        f.alloc()
        f.flush()
        f.clobber()
        f.spill()
        fn = self.fn_name(target)
        t = node.name
        if t in self.pearl_names:
            pid = self.pearl_ids.setdefault(t, len(self.pearl_ids))
            f.emit(f"sp = rt_call_pearl({pid}, {fn}, {c_string(t)}, sp);")
        else:
            f.emit(f"sp = {fn}(sp);")
        f.reload()
        f.known = 0

    def dispatch(self, f, node):
        """Call a word that has several meanings: the one in force right now."""
        t = node.name
        f.alloc()
        f.flush()
        f.clobber()
        f.spill()
        f.emit(f"switch (cur{self.by_name[t][0]}) {{")
        for i in self.by_name[t]:
            fn = self.fn_name(i)
            if t in self.pearl_names:
                pid = self.pearl_ids.setdefault(t, len(self.pearl_ids))
                f.emit(f"case {i}: sp = rt_call_pearl({pid}, {fn}, {c_string(t)}, sp); break;")
            else:
                f.emit(f"case {i}: sp = {fn}(sp); break;")
        if t in YOURS_WINS:
            f.emit("default: {")
            self.builtin(f, node)
            f.flush()
            f.emit("}")
        else:
            f.emit(f"default: {self.die_unknown(node)}")
        f.emit("}")
        f.reload()
        f.known = 0

    def sweep(self, f, node, at, top_level):
        t = node.name
        f.alloc()
        f.flush()
        f.clobber()
        msg = f"{where(node.tok)}: nobody in the sea knows the word `{shown(t)}` yet, so `sweep` can't run it."
        if t not in self.by_name:
            f.emit("if (sp < 2) rt_underflow(\"sweep\", 2);")
            f.emit(f"rt_die(\"%s\", {c_string(msg)});")
            return
        f.spill()
        pid = self.pearl_ids.setdefault(t, len(self.pearl_ids)) if t in self.pearl_names else -1
        f.emit("{ long (*fp)(long) = 0;")
        f.emit(f"switch ({self.state(t)}) {{")
        for i in self.meanings(t):
            for j in (self.by_name[t] if t not in self.varied else [i]):
                f.emit(f"case {j}: fp = {self.fn_name(i)}; break;")
        f.emit("}")
        if len(self.by_name[t]) > 1:
            # the word can be defined again while the sweep runs: look it up for every n, as the interpreter does
            f.emit(f"if (fp) fp = {self.sweep_caller(t)};")
        f.emit(f"if (!fp) {{ if (sp < 2) rt_underflow(\"sweep\", 2); rt_die(\"%s\", {c_string(msg)}); }}")
        f.emit(f"sp = rt_sweep({pid}, fp, {c_string(t)}, sp); }}")
        f.reload()
        f.known = 0

    def sweep_caller(self, t):
        """A function that calls t's meaning at the moment of each call."""
        if t not in self.sweep_callers:
            name = f"sweepcall{len(self.sweep_callers)}_{c_name(t)}"
            lines = [f"static long {name}(long sp) {{", f"  switch ({self.state(t)}) {{"]
            for i in self.meanings(t):
                for j in (self.by_name[t] if t not in self.varied else [i]):
                    lines.append(f"  case {j}: return {self.fn_name(i)}(sp);")
            lines += ["  }", "  return sp;", "}"]
            self.sweep_callers[t] = (name, lines)
        return self.sweep_callers[t][0]

    # -- calling your own words. The interpreter looks a word up when the call happens, so a
    # word can be defined late, defined again, defined inside another word or inside an `if`.
    # Each name keeps a "current meaning" number, set where each definition is reached.
    def state(self, name):
        return f"cur{self.by_name[name][0]}"

    def unknown(self, node, extra=""):
        t = node.name
        return f"{where(node.tok)}: nobody in the sea knows the word `{shown(t)}`{extra}"

    def die_unknown(self, node):
        """C that stops with the interpreter's message, whose "did you mean" names only a builtin or a word
        defined at the moment of the call: the best match among those is picked when the call happens."""
        t = node.name
        code = []
        for hint, needs in hint_options(t, list(BUILTINS) + sorted(set(self.by_name) - {t})):
            msg = c_string(self.unknown(node, "." + hint))
            later = [w for w in needs if w not in BUILTINS]  # words that may not be defined yet
            if not later:  # always there: the search stops here
                code.append(f'rt_die("%s", {msg});')
                return " else ".join(code)
            test = " && ".join(f"{self.state(w)} >= 0" for w in later)
            code.append(f'if ({test}) rt_die("%s", {msg});')
        code.append(f'rt_die("%s", {c_string(self.unknown(node, "."))});')
        return " else ".join(code)

    def meanings(self, name):
        """The definitions a call to name can land on (all of them for a word defined differently twice)."""
        idxs = self.by_name.get(name, [])
        return list(idxs) if name in self.varied else idxs[-1:]

    def word(self, f, node, at, top_level):
        t = node.name
        if t not in self.by_name:
            return self.builtin(f, node)
        if t in self.varied:
            return self.dispatch(f, node)
        target = self.by_name[t][-1]
        sure = top_level and t in self.sure  # defined above, outside any if or loop: no check needed
        if not sure and t in YOURS_WINS:
            # before the program's own definition runs, the built-in answers, as in the interpreter
            f.flush()
            f.clobber()
            f.spill()
            f.emit(f"if ({self.state(t)} >= 0) {{")
            self.call(f, node, target)
            f.emit("} else {")
            self.builtin(f, node)
            f.flush()
            f.emit("}")
            f.reload()
            f.known = 0
            return
        if not sure:
            f.flush()
            f.emit(f"if (UNLIKELY({self.state(t)} < 0)) {{ {self.die_unknown(node)} }}")
        if self.inline[target]:
            self.body(f, self.prog.defs[target].body, target + 1, False)
        else:
            self.call(f, node, target)

    def builtin(self, f, node):
        t = node.name
        if t not in QUIET:
            f.alloc()
        if t in BINOPS:
            b, a = f.pop(t, 2), f.pop(t, 2)
            if a.const is not None and b.const is not None:
                r = fold(t, a.const, b.const)
                if r is not None:
                    f.push(f.const(r))
                    return
            safe = f"{BINOPS[t]}({a.expr}, {b.expr})"
            if not f.loops:
                f.push(f.temp(safe))
            elif any(x.const is not None and not SMALL_MIN <= x.const <= SMALL_MAX for x in (a, b)):
                f.alloc()
                f.push(f.vtemp(safe))  # a big constant: the fast copy can't use its small-number forms
            else:
                name = f.name()
                f.op([f"{f.pad}{name} = {safe};"], [f.pad + FAST[t].format(r=name, a=a.expr, b=b.expr)])
                f.push(Item(name))
        elif t == "dup":
            x = f.pop(t, 1); f.push(x); f.push(x)
        elif t == "drop":
            f.pop(t, 1)
        elif t == "swap":
            b, a = f.pop(t, 2), f.pop(t, 2); f.push(b); f.push(a)
        elif t == "over":
            b, a = f.pop(t, 2), f.pop(t, 2); f.push(a); f.push(b); f.push(a)
        elif t == "rot":
            c, b, a = f.pop(t, 3), f.pop(t, 3), f.pop(t, 3); f.push(b); f.push(c); f.push(a)
        elif t == "depth":
            f.push(f.temp(f.depth_expr()))  # always small
        elif t == "fold":
            f.flush(); f.clobber(); f.emit("rt_fold(sp);")
        elif t == ".s":
            f.flush(); f.emit("rt_dots(sp);")
        elif t == ".":
            x = f.pop(t, 1)
            if x.const is not None:
                f.alloc()  # a big constant may need big numbers to print
            f.emit(f"rt_print({x.expr});")
        elif t == "emit":
            f.emit(f"rt_emit({f.pop(t, 1).expr});")
        elif t == ".bed":
            f.spill(); f.emit("rt_dotbed();")
        elif t == ".pearls":
            f.emit("rt_dotpearls();")
        elif t == "bury":
            addr, v = f.pop(t, 2), f.pop(t, 2)
            if addr.const is not None and DIRECT_LO <= addr.const <= DIRECT_HI:
                self.direct.add(addr.const)
                if f.loops and v.const is not None and not SMALL_MIN <= v.const <= SMALL_MAX:
                    # a big number into a cell: the fast copy promises small cells, so it hands over here
                    name = f.cell_name(addr.const)
                    f.gen.loop_written[f.loops[0]].add(addr.const)
                    f.op([f"{f.pad}{name} = {v.expr};"], [f"{f.pad}{name} = {v.expr};", f"{f.pad}BAIL_AFTER;"])
                else:
                    f.bury_const(addr.const, v.expr)
            elif f.loops:
                def put(fn, check):
                    def emit():
                        f.open(f"if ({f.guard(addr.expr)}) {{")
                        f.spill(); f.emit(f"{fn}({addr.expr}, {v.expr});"); f.reload(check)
                        f.close(f"}} else {fn}({addr.expr}, {v.expr});")
                    return emit
                if v.const is not None and not SMALL_MIN <= v.const <= SMALL_MAX:
                    put("rt_bury", True)()  # a big constant: both copies alike, and the reload checks the cells
                elif addr.const is not None and not SMALL_MIN <= addr.const <= SMALL_MAX:  # a big address: f_bury only takes small ones
                    f.op(f.capture(put("rt_bury", False)), f.capture(put("rt_bury", False)))
                else:  # in the fast copy the number written is small, so the cells stay small
                    f.op(f.capture(put("rt_bury", False)), f.capture(put("f_bury", False)))
            else:
                f.emit(f"rt_bury({addr.expr}, {v.expr});")
        elif t == "dig":
            addr = f.pop(t, 1)
            if addr.const is not None and DIRECT_LO <= addr.const <= DIRECT_HI:
                self.direct.add(addr.const)
                f.push(f.dig_const(addr.const))
            elif f.loops:
                name = f.name()

                def get(fn, check):
                    def emit():
                        f.open(f"if ({f.guard(addr.expr)}) {{")
                        f.spill(); f.emit(f"{name} = {fn}({addr.expr});")
                        f.close(f"}} else {name} = {fn}({addr.expr});")
                        if check:
                            f.emit(f"if (FB({name} & 1)) BAIL_AFTER;")
                    return emit
                # f_dig only takes a small address: a big constant one goes the safe way in both copies
                big = addr.const is not None and not SMALL_MIN <= addr.const <= SMALL_MAX
                fast = "rt_dig" if big else "f_dig"
                f.op(f.capture(get("rt_dig", False)), f.capture(get(fast, True)))
                f.push(Item(name))
            else:
                f.push(f.temp(f"rt_dig({addr.expr})"))
        elif t == "drain":
            f.emit("rt_drain();"); f.reload()  # the drained cells read 0
        elif t in ("digsum", "altsum"):
            b, x = f.pop(t, 2), f.pop(t, 2)
            f.push(f.vtemp(f"v_digits({x.expr}, {b.expr}, {1 if t == 'altsum' else 0})"))
        elif t == "prime":
            f.push(f.vtemp(f"v_prime({f.pop(t, 1).expr})"))
        elif t == "spf":
            f.push(f.vtemp(f"v_spf({f.pop(t, 1).expr})"))
        elif t == "factorings":
            f.push(f.vtemp(f"v_factorings({f.pop(t, 1).expr})"))
        elif t == "power":
            k, a = f.pop(t, 2), f.pop(t, 2)
            f.push(f.vtemp(f"v_power({a.expr}, {k.expr})"))
        elif t == "echo":
            hi, lo = f.pop(t, 2), f.pop(t, 2)
            f.spill()
            f.push(f.vtemp(f"rt_echo({lo.expr}, {hi.expr})"))
        elif t == "hush":
            f.emit("rt_hush();")
        elif t == "wave":
            hi, lo = f.pop(t, 2), f.pop(t, 2)
            f.push(f.vtemp(f"rt_wave({lo.expr}, {hi.expr})"))
        elif t == "want":
            f.emit(f"if ({f.pop(t, 1).expr} == 0) rt_sink(0, 0);")
        elif t == "more":
            f.emit("rt_sink(1, 0);")
        elif t == "aim":
            f.emit(f"rt_sink(2, {f.pop(t, 1).expr});")
        elif t == "worlds":
            f.push(f.temp("MKV(sunk)"))
        else:
            # a word defined nowhere: the run stops when it gets here, after printing what came before
            f.flush()
            f.emit(self.die_unknown(node))

    def pearl_scan(self, nodes):
        for n in nodes:
            if isinstance(n, PearlDecl):
                self.pearl_names.add(n.name)
            elif isinstance(n, Sweep):
                self.sweep_names.add(n.name)
            for sub in (getattr(n, "body", None), getattr(n, "then", None), getattr(n, "other", None)):
                if isinstance(sub, list):
                    self.pearl_scan(sub)

    def render(self, lines, decls=()):
        out, decls = [], list(decls)
        self.render_into(lines, out, decls, None)
        glo, ghi = (min(self.promoted), max(self.promoted)) if self.promoted else (0, 0)
        head = ["  V " + ", ".join(decls[i:i + 16]) + ";" for i in range(0, len(decls), 16)]
        return head + [ln.replace("@@GLO@@", str(glo)).replace("@@GHI@@", str(ghi)) for ln in out]

    def render_into(self, lines, out, decls, mode):
        """mode: None outside the loop copies, "fast" or "safe" inside them. The safe copy gets a
        label before (B) and after (A) every op, where the fast copy can hand over."""
        i = 0
        while i < len(lines):
            ln = lines[i]
            i += 1
            if isinstance(ln, str):
                out.append(ln)
                continue
            kind = ln[0]
            if kind == "op":
                _, k, safe, fast = ln
                if mode == "fast":
                    fast = [x.replace("BAIL_BEFORE", f"goto B{k}").replace("BAIL_AFTER", f"goto A{k}")
                            if isinstance(x, str) else x for x in fast]
                    self.render_into(fast, out, decls, mode)
                    continue
                if mode == "safe":
                    out.append(f"B{k}: ;")
                self.render_into(safe, out, decls, mode)
                if mode == "safe":
                    out.append(f"A{k}: ;")
                continue
            if kind == "centry":
                _, L, pad, k = ln
                r = self.cache_r.get(L, 0)
                if mode == "fast" and r and L not in self.cache_bad:
                    names = [f"ls{L}_{j}" for j in range(1, r + 1)]
                    decls += names
                    out.append(f"{pad}if (FB(sp < {r + 1})) goto B{k};")
                    out += [f"{pad}{nm} = S[sp - {j + 1}];" for j, nm in enumerate(names, 1)]
                    out.append(f"{pad}if (FB(({' | '.join(names)}) & 1)) goto B{k};")
                elif mode == "safe":
                    out.append(f"B{k}: ;")
                continue
            if kind == "cpop":
                _, k, L, load, cached, uncached = ln
                if mode == "fast":
                    use = cached if L not in self.cache_bad else uncached
                    out += [x.replace("BAIL_AFTER", f"goto A{k}") for x in use]
                    continue
                if mode == "safe":
                    out.append(f"B{k}: ;")
                out += load
                if mode == "safe":
                    out.append(f"A{k}: ;")
                continue
            if kind == "crefresh":
                _, L, pad, mem, dirty, k = ln
                r = self.cache_r.get(L, 0)
                if mode == "fast" and r and L not in self.cache_bad:
                    moves, reads = [], []
                    for j in range(1, r + 1):
                        nm = f"ls{L}_{j}"
                        if -1 - j in mem:
                            if mem[-1 - j].expr != nm:
                                moves.append((nm, mem[-1 - j].expr))
                        elif -1 - j in dirty:  # written, but by an if whose ways disagree: read it back
                            reads.append(nm)
                            moves.append((nm, f"S[sp - {j + 1}]"))
                    if moves:  # all at once: one may read another's old value
                        out.append(pad + "{ " + "V " + ", ".join(f"n{i} = {e}" for i, (_, e) in enumerate(moves)) + "; "
                                   + " ".join(f"{nm} = n{i};" for i, (nm, _) in enumerate(moves)) + " }")
                    if reads:
                        out.append(f"{pad}if (FB(({' | '.join(reads)}) & 1)) goto A{k};")
                elif mode == "safe":
                    out.append(f"A{k}: ;")
                continue
            if kind == "gc":
                if mode != "fast" or ln[1] in self.allocs:
                    self.render_into(ln[2], out, decls, mode)
                continue
            if kind == "reload":
                _, L, pad, k = ln
                cells = self.loop_cells[L]
                out += [f"{pad}{nm} = bed[{c} + BED_OFF];" for c, nm in sorted(cells.items())]
                if k and mode == "fast" and cells:
                    out.append(f"{pad}if (FB(({' | '.join(cells.values())}) & 1)) goto A{k};")
                elif k and mode == "safe":
                    out.append(f"A{k}: ;")
                continue
            _, L, pad = ln
            cells, written = self.loop_cells[L], self.loop_written[L]
            if kind == "pre":
                if self.fast_copies and L not in self.allocs:
                    # the fast copy never polls, so garbage left by an earlier loop is collected here first
                    out.append(f"{pad}if (UNLIKELY(gc_due)) gc_run(sp);")
                decls += [nm for _, nm in sorted(cells.items())]
                out += [f"{pad}{nm} = bed[{c} + BED_OFF];" for c, nm in sorted(cells.items())]
            elif kind in ("post", "spill"):
                out += [f"{pad}bed[{c} + BED_OFF] = {cells[c]};" for c in sorted(written)]
            elif kind == "copies":
                j = i
                while lines[j][:2] != ("end", L):
                    j += 1
                body, i = lines[i:j], j + 1
                if not self.fast_copies:
                    self.render_into(body, out, decls, None)
                    continue
                if cells:  # the fast copy needs every cell small to start; otherwise the safe copy runs
                    out.append(f"{pad}if (FB(({' | '.join(cells.values())}) & 1)) goto S{L};")
                self.render_into(body, out, decls, "fast")
                out.append(f"{pad}goto E{L};")
                out.append(f"S{L}: ;")
                self.render_into(body, out, decls, "safe")
                out.append(f"E{L}: ;")

    def generate(self):
        from .interp import uses_worlds
        self.worlds = uses_worlds(self.prog)  # the same test as the interpreter: a world word anywhere
        self.pearl_names, self.sweep_names, self.sweep_callers = set(), set(), {}
        self.pearl_scan(self.prog.body)
        for d in self.prog.defs:
            self.pearl_scan(d.body)
        for name in sorted(self.pearl_names):
            self.pearl_ids.setdefault(name, len(self.pearl_ids))
        self.plan_inlining()
        reach = self.reachable()
        funcs = []
        for i, d in enumerate(self.prog.defs):
            if i not in reach or self.inline[i]:
                continue  # never called (or always copied into its callers): no function needed
            f = Fn(self)
            f.emit("GC_POLL(sp);")
            f.emit("if (UNLIKELY(++rt_depth > RT_MAX_DEPTH)) rt_too_deep();")
            self.body(f, d.body, i + 1, False)
            f.flush()
            f.emit("rt_depth--;")
            f.emit("return sp;")
            funcs.append((self.fn_name(i), f))
        self.def_seen = 0
        main = Fn(self)
        for name in sorted(self.by_name):
            main.emit(f"cur{self.by_name[name][0]} = -1;")  # every world starts before any definition
        self.body(main, self.prog.body, 0, True)
        main.flush()
        main.emit("return sp;")
        lo = min(self.direct, default=0)
        hi = max(self.direct, default=0)
        off = max(4096, -lo + 1)
        out = [f"#define BED_OFF {off}",
               f"#define BED_INIT {max(65536, off + hi + 1)}",
               f"#define N_PEARL_WORDS {max(1, len(self.pearl_ids))}",
               '#include "trawl_rt.h"',
               f"static V K[{max(1, len(self.consts))}];"]
        out += [f"static int cur{self.by_name[name][0]} = -1;" for name in sorted(self.by_name)]
        out += [f"static long {name}(long sp);" for name, _ in funcs]
        for _, lines in self.sweep_callers.values():
            out += lines
        for name, fn in funcs:
            out.append(f"static long {name}(long sp) {{")
            out += self.render(fn.lines, fn.decls)
            out.append("}")
        out.append("static void trawl_init_consts(void) {")
        out.append(f"  rt_world_mode = {1 if self.worlds else 0};")
        for i, n in enumerate(self.consts):
            out.append(f'  K[{i}] = v_from_str("{n}");')
        out.append("}")
        out.append("static long trawl_main(long sp) {")
        out += self.render(main.lines, main.decls)
        out.append("}")
        code = "\n".join(out) + "\n"
        stamp = hashlib.sha256(code.encode()).hexdigest()[:16]  # a save file only resumes the program that wrote it
        return (f"/* made by the Trawl compiler from {os.path.basename(self.file)}. edit the .trawl file, not this one. */\n"
                f'#define TRAWL_PROG_HASH "{stamp}"\n' + code)


def to_c(prog, file="<program>", fast_copies=True):
    return Gen(prog, file, fast_copies).generate()


def find_cc():
    for cc in (os.environ.get("CC"), "gcc", "clang", "cc"):
        if cc and shutil.which(cc):
            return cc
    raise TrawlError("no C compiler found. install gcc or clang (on Windows: w64devkit or MSYS2), or set CC")


def build(prog, out_path, file="<program>", opt="-O2", keep_c=None, fast_copies=True, bail_every=0):
    """Compile a parsed program to a native executable at out_path.
    bail_every=N (tests only): the fast copy of each loop hands over to the safe copy at every Nth check."""
    code = to_c(prog, file, fast_copies)
    if bail_every:
        code = f"#define TRAWL_BAIL_EVERY {int(bail_every)}\n" + code
    cc = find_cc()
    with tempfile.TemporaryDirectory() as tmp:
        c_path = keep_c or os.path.join(tmp, "prog.c")
        with open(c_path, "w", encoding="utf-8") as fh:
            fh.write(code)
        cmd = [cc, opt, "-std=gnu99", "-w", "-I", RUNTIME, "-o", out_path, "-x", "c", c_path, "-x", "none"]  # C whatever its name
        if os.name == "nt":  # Windows gives a program 1 MB of stack unless asked: ask for 256 MB
            cmd.append("-Wl,--stack,268435456")
        elif sys.platform == "darwin":
            cmd.append("-Wl,-stack_size,0x10000000")
        else:  # elsewhere the program runs on a thread of its own with a big stack (see trawl_rt.h)
            cmd.append("-pthread")
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise TrawlError("the C compiler refused the generated code (this is a Trawl bug, please report it):\n" + r.stderr[-3000:])
    return out_path
