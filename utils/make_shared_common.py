#!/usr/bin/env python3
"""Write shared_common.tex: what e_class gives a manuscript, for pdfLaTeX and any class.

    python3 utils/make_shared_common.py <paper>/distribution/shared_common.tex

An article written with e_class goes to arXiv or a journal under another class. The file written
here lets its text compile there unchanged. It is self-contained: it reads nothing from this
repository and needs TeX Live packages only, so it is submitted with the paper.

The notation and the colours are read from c310_math_symbol.tex and c120_color.tex, so edit those
and run this again. PREAMBLE and SETTINGS below hold what those two files cannot say to pdfLaTeX,
and the settings of c110_layout.tex and c320_math_env.tex that show in the text.

The main file of each target keeps what depends on its class or its paper: the theorem
environments, the bibliography, the title. It loads amsthm, where the class does not, before this
file.

Small letters of \\mathbb, \\mathcal and \\mathscr are covered one at a time: \\mathcal{a} is right,
and \\mathcal{ab} prints wrong signs without an error.
"""
import re
import sys
from pathlib import Path

FRAGMENTS = Path(__file__).resolve().parent.parent / "e_style" / "sty_components"

PREAMBLE = r"""% Notation and settings for this paper under a standard class. Self-contained: it needs
% TeX Live packages only. Generated file: do not edit.
\usepackage{etoolbox}
\usepackage{amsmath,amssymb,mathtools,mathrsfs,stmaryrd,dsfont,bbm}
\usepackage{graphicx,xcolor,booktabs,float,etoc,enumitem}
\usepackage{tikz}
\usetikzlibrary{positioning,arrows.meta,calc}
\providecommand{\symbf}{\boldsymbol}
\providecommand{\symrm}{\mathrm}
\providecommand{\lBrack}{\llbracket}
\providecommand{\rBrack}{\rrbracket}
\providecommand{\theHequation}{}
% \mathbb, \mathcal and \mathscr have capitals only and print a wrong sign for the rest without
% an error. #1 is the alphabet and #2 the font of its small letters.
\DeclareMathAlphabet{\sharedscript}{U}{BOONDOX-calo}{m}{n}
\SetMathAlphabet{\sharedscript}{bold}{U}{BOONDOX-calo}{b}{n}
\newcommand{\sharedalphabet}[2]{%
  \csletcs{shared#1}{#1}%
  \renewcommand{\do}[1]{\csdef{shared@#1@##1}{#2{##1}}}%
  \docsvlist{a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r,s,t,u,v,w,x,y,z}%
  \renewcommand{\do}[1]{\csdef{shared@#1@##1}{\PackageError{shared_common}{No ##1 in #1}{}}}%
  \docsvlist{0,1,2,3,4,5,6,7,8,9}%
  \expandafter\renewrobustcmd\csname #1\endcsname[1]{%
    \ifcsdef{shared@#1@\detokenize{##1}}{\csuse{shared@#1@\detokenize{##1}}}{\csuse{shared#1}{##1}}}}
\sharedalphabet{mathbb}{\mathbbm}
\csdef{shared@mathbb@1}{\mathds{1}}
\sharedalphabet{mathcal}{\sharedscript}
\sharedalphabet{mathscr}{\sharedscript}
"""

SETTINGS = r"""\setlist{noitemsep}
\AtBeginDocument{%
  \def\sectionautorefname{Section}\def\subsectionautorefname{Section}%
  \def\subsubsectionautorefname{Section}\def\appendixautorefname{Appendix}%
  \def\figureautorefname{Figure}\def\tableautorefname{Table}\def\equationautorefname{Equation}%
  \def\theoremautorefname{Theorem}\def\propositionautorefname{Proposition}%
  \def\lemmaautorefname{Lemma}\def\corollaryautorefname{Corollary}%
  \def\definitionautorefname{Definition}\def\exampleautorefname{Example}%
  \def\remarkautorefname{Remark}\def\algorithmautorefname{Algorithm}}
% \begin{proof}[X] prints "Proof (X)." where the class defines proof as amsthm does.
\makeatletter
\ifcsname\string\proof\endcsname
  \expandafter\let\expandafter\shared@proof\csname\string\proof\endcsname
  \let\shared@endproof\endproof
  \renewenvironment{proof}[1][]{%
    \if\relax\detokenize{#1}\relax
      \def\shared@prooflabel{\proofname}%
    \else
      \def\shared@prooflabel{\proofname\ (#1)}%
    \fi
    \shared@proof[\shared@prooflabel]}{\shared@endproof}
\fi
\makeatother
"""

# Capital Greek letters that pdfLaTeX has no command for, since they look like Latin ones.
LATIN_CAPITALS = {"Alpha": "A", "Beta": "B", "Epsilon": "E", "Zeta": "Z", "Eta": "H", "Iota": "I",
                  "Kappa": "K", "Mu": "M", "Nu": "N", "Rho": "P", "Tau": "T", "Chi": "X"}

# In a fragment, each of these would tie the output to this repository or to LuaLaTeX.
FOREIGN = re.compile(r"\\(input|include|RequirePackage|usepackage|directlua|setmathfont"
                     r"|sym(?!bf\b|rm\b)[a-z]+)\b")


def bold_greek(match: re.Match[str]) -> str:
    """pdfLaTeX's \\mathbf leaves Greek unchanged, without an error."""
    name = match.group(1)
    if name in LATIN_CAPITALS:
        return rf"\mathbf{{{LATIN_CAPITALS[name]}}}"
    return rf"\boldsymbol{{\{name}}}"


def fragment(name: str) -> str:
    """The code of one fragment, without its comments, for pdfLaTeX."""
    lines = (FRAGMENTS / name).read_text(encoding="utf-8").splitlines()
    code = [re.sub(r"(?<!\\)%.*", "%", line).rstrip() for line in lines
            if line.strip() and not line.lstrip().startswith("%") and line.strip() != r"\endinput"]
    text = "\n".join(code) + "\n"
    if found := FOREIGN.search(text):
        raise SystemExit(f"{name}: {found.group(0)} does not work outside e_style; "
                         "provide it in PREAMBLE or keep it out of this fragment")
    return re.sub(r"\\mathbf\{\\([A-Za-z]+)\}", bold_greek, text)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: make_shared_common.py <output file>")
    text = (PREAMBLE + fragment("c310_math_symbol.tex") + fragment("c120_color.tex") + SETTINGS)
    Path(sys.argv[1]).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
