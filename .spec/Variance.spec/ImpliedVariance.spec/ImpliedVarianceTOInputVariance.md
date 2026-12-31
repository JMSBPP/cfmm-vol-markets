

[\(\sigma_{\texttt{IV}}\)][ImpliedVarianceTOInputVariance] ImpliedVariance -> InputVariance { 
	- Given \(\sigma_{\texttt{IV}}\)We now it is passed to be part of a fixed leg
	- Then, we need the user to have a way to select \(\psi \, ()\)
	- The first \(\psi\, ()\) is going to be induced by \(\pi^{\texttt{ATM-straddle}}\)
    - Create \(\mathcal{E}^{\texttt{ATM-straddle}}\) 
	- Measure \(\pi^{\texttt{ATM-straddle}}\)
	- Estimate relation of \(\sigma_{\texttt{RV}}\) with \(\pi^{\texttt{ATM-straddle}}\)
} -> [\(\sigma_{\texttt{IV}} \, \mapsto \sigma_{K}\)]


Note that to get a ImpliedVariance we need to pass
```
const ImpliedVarianceArgs = struct {
      strike: AnchorSignal,
      expiration: WindowV2
};
```
Initially we pass arbitrary admissible strikes and a fixed window of one day

\[
     \begin{aligned}
         (i_K, \bar{W}) \mapsto \sigma_{\texttt{iv}} \, (i_K, \bar{W})
    \end{aligned}
\]

Then this is passed to be the input strike variance, which turns on the fixed variance leg of a variance claim:

\[
     \begin{aligned}
         \sigma_{\texttt{iv}} \, (i_K, \bar{W}) \, \mapsto \sigma_{K} \, (\bar{W}) \, \mapsto \, \texttt{FixedLeg} \, (\sigma_{K} \, (\bar{W}))
    \end{aligned}
\]

> An event can be emitted here to confirm it is received

Now we need for building VarianceLegPair a ToBeRealizedVariance (Tick) instance which represents an ongoing realized Variance

Then we have:

\[
\begin{aligned}
\bar{W} \, \mapsto \, \sigma_{\texttt{rv}}^{\text{to-be}} \, (\bar{W}) \\
\sigma_{\texttt{rv}}^{\text{to-be}} \, (\bar{W}) \, \mapsto \,  \texttt{FloatingLeg} \, (\sigma_{\texttt{rv}}^{\text{to-be}} \, (\bar{W}))
\end{aligned}
\]


Then:

\[
\begin{aligned}
      \Big (\texttt{FixedLeg} \, (\sigma_{K} \, (\bar{W})), \texttt{FloatingLeg} \, (\sigma_{\texttt{rv}}^{\text{to-be}} \, (\bar{W})) \, \Big ) \, \mapsto \, \texttt{VarianceLegPair} \, \bigg ( \, \Big (\texttt{FixedLeg} \, (\sigma_{K} \, (\bar{W})), \texttt{FloatingLeg} \, (\sigma_{\texttt{rv}}^{\text{to-be}} \, (\bar{W})) \, \Big ) \, \bigg)
\end{aligned}
\]


Given:


\[
\begin{aligned}
    \Big (\texttt{Linear} \mid \texttt{Spread} , \texttt{VarianceLegPair} \, \bigg ( \, \Big (\texttt{FixedLeg} \, (\sigma_{K} \, (\bar{W})), \texttt{FloatingLeg} \, (\sigma_{\texttt{rv}}^{\text{to-be}} \, (\bar{W})) \, \Big ) \, \bigg)  \mapsto  \texttt{LinearVarianceSpread} \, (\texttt{VarianceLegPair} \, \bigg ( \, \Big (\texttt{FixedLeg} \, (\sigma_{K} \, (\bar{W})), \texttt{FloatingLeg} \, (\sigma_{\texttt{rv}}^{\text{to-be}} \, (\bar{W})) \, \Big ) \, \bigg)))
\end{aligned}
\]


