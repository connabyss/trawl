# Trawl for VS Code

Syntax highlighting for [Trawl](https://github.com/connabyss/trawl), a tiny stack language for hunting patterns in whole numbers, and for its older `.tide` programs.

![Trawl highlighted in VS Code's default dark and light themes](https://raw.githubusercontent.com/connabyss/trawl/main/editors/vscode/media/highlighting.png)

Open a `.trawl` or `.tide` file and it lights up: comments, numbers, `." text"`, your own words (`: name ... ;`), the structure words (`if else then`, `[ ]`, `use`, `pearl`, `sweep`) and the built-ins listed in [`trawl/lang.py`](https://github.com/connabyss/trawl/blob/main/trawl/lang.py).

Get Trawl itself with `pipx install trawl-lang`, then run a program with `trawl run hello.trawl` (or `trawl fast hello.trawl` for the native compiler). Or try it in the browser: [the playground](https://connabyss.github.io/trawl/).

## A quirk from the spec

Per [`docs/SPEC.md`](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) section 1, `#` starts a comment **except** on a line that also contains `."` text. The grammar treats such a whole line as a text line, so a `#` inside printed text isn't painted as a comment. Put comments on their own lines.

## Build it from source

```sh
npx --yes @vscode/vsce package
code --install-extension trawl-lang-0.1.0.vsix
```

Or open this folder in VS Code and press **F5** to try the grammar in an Extension Development Host.

The grammar was written by [@mamoun123121314](https://github.com/mamoun123121314) (#60), with a fix by [@200msEthan](https://github.com/200msEthan) (#67).
