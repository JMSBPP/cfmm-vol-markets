

From [\(W\)](.spec/TickMoments.spec/Window.spec) and [\(\texttt{tick}\)](.spec/cfmm_types.spec/Tick.spec)

\[
	\begin{aligned}
		\sigma_{\texttt{RV}} (W) = \frac{1}{W} \, \sum_{j=1}^{W}\, \Big (\texttt{tick}_j - \texttt{tick}_{\mu} \, (j) \Big)^{2}
	\end{aligned}
\]

The mean is rolling at each timepoint, not frozen over the window: \(\texttt{tick}_{\mu}(j) = \big\lfloor \frac{1}{W_{\text{day}}} \sum_{s=j-W_{\text{day}}+1}^{j} \texttt{tick}(s) \big\rfloor\), matching the deployed oracle (see [FloatingLeg](../FloatingLeg.spec/FloatingLeg.md)).

\[
	\begin{aligned}
	\end{aligned}
\]




