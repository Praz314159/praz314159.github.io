<!--
LaTeX macros for the essay's math, read by the build before essay.md.
Ported from thesis_v2/papers/framework/paperstyle.sty (generic cryptography
only), with the same names so math moves between the thesis and the essay.
Changed for the web: \EuScript -> \mathcal (\lang, \rel, \dist), and
\Hash uses \mathtt instead of \mathlarger{\texttt{}}.
-->

<!-- Parties -->
\newcommand{\Adver}{\mathcal{A}}
\newcommand{\Bdver}{\mathcal{B}}
\newcommand{\Chall}{\mathcal{C}}
\newcommand{\Prover}{\mathcal{P}}
\newcommand{\Verifier}{\mathcal{V}}

<!-- Asymptotics and complexity -->
\newcommand{\negl}{\mathsf{negl}}
\newcommand{\poly}{\mathsf{poly}}
\newcommand{\np}{\mathsf{NP}}

<!-- Sampling and operators -->
\newcommand{\sample}{\overset{\$}{\leftarrow}}
\newcommand{\rsample}{\overset{\$}{\rightarrow}}
\newcommand{\concat}{\mathbin\Vert}
\newcommand{\fullmid}{\;\middle\vert\;}
\newcommand{\Mod}[1]{\ (\mathrm{mod}\ #1)}
\newcommand{\twonorm}[1]{\left\|#1\right\|_{2}}
\newcommand{\infnorm}[1]{\left\|#1\right\|_{\infty}}
\newcommand{\sem}[1]{\llbracket #1 \rrbracket}
\newcommand{\trans}{\intercal}

<!-- Scheme syntax -->
\newcommand{\Setup}{\mathsf{Setup}}
\newcommand{\KeyGen}{\mathsf{KeyGen}}
\newcommand{\Enc}{\mathsf{Enc}}
\newcommand{\Sign}{\mathsf{Sign}}
\newcommand{\Verify}{\mathsf{Verify}}
\newcommand{\Sig}{\mathsf{Sig}}
\newcommand{\pk}{\mathsf{pk}}
\newcommand{\sk}{\mathsf{sk}}
\newcommand{\pubp}{\mathsf{pp}}
\newcommand{\aux}{\mathsf{aux}}
\newcommand{\Mspace}{\mathsf{M}}
\newcommand{\Hash}{\mathtt{H}}

<!-- Commitments -->
\newcommand{\Commit}{\mathsf{Commit}}
\newcommand{\Open}{\mathsf{Open}}
\newcommand{\Com}{\mathsf{Com}}
\newcommand{\com}{\mathsf{com}}

<!-- Proofs, oracles and relations -->
\newcommand{\NIZK}{\mathsf{NIZK}}
\newcommand{\Prove}{\mathsf{Prove}}
\newcommand{\crs}{\mathsf{crs}}
\newcommand{\simsetup}{\mathsf{SimSetup}}
\newcommand{\extract}{\mathsf{Extract}}
\newcommand{\transcript}{\mathsf{Tr}}
\newcommand{\lang}{\mathcal{L}}
\newcommand{\rel}{\mathcal{R}}
\newcommand{\oracle}{\mathsf{RO}}
\newcommand{\ROM}{\mathsf{ROM}}
\newcommand{\FS}[1]{\mathsf{FS}[#1]}

<!-- Algebra -->
\newcommand{\group}{\mathbb{G}}
\newcommand{\pair}{\mathsf{e}}
\newcommand{\gen}{\mathsf{GGen}}
\newcommand{\F}{\mathbb{F}}
\newcommand{\Fp}{\mathbb{F}_{p}}
\newcommand{\Fq}{\mathbb{F}_{q}}
\newcommand{\Zp}{\mathbb{Z}_{p}}
\newcommand{\Zq}{\mathbb{Z}_{q}}
\newcommand{\Rp}{\mathcal{R}_{p}}
\newcommand{\Rq}{\mathcal{R}_{q}}
\newcommand{\dist}{\mathcal{D}}
\newcommand{\vol}{\mathsf{Vol}}
