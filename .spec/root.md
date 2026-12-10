
\[
	\begin{aligned}
		\Big (\Delta_i \Big ) \, \overbrace{\leadsto}^{\texttt{TickLattice}} \, \Big (\sigma_F, \mu_F, [\sigma_l, \sigma_u]\Big ) 
	\end{aligned}
\]

\[
	\begin{aligned}
		\Big (\sigma_F, \mu_F, [\sigma_l, \sigma_u]\Big ) \, \overbrace{\leadsto}^{\texttt{CEV.TickStrikes}} \, \bigg (N_K, \Big\{ (i_K, \sigma (i_K), \mu (i_K))\Big\}_{j=1}^{N_K} \bigg)
	\end{aligned}
\]


\[
	\begin{aligned}
	    \bigg (W\, , \, \bigg (N_K, \Big\{ (i_K, \sigma (i_K), \mu (i_K))\Big\}_{j=1}^{N_K} \bigg) \, \bigg )\, \overbrace{\leadsto}^{\texttt{CEV.TickPath}} \, \bigg (W\, ,\, \{i \, (t_j)\}_{j=1}^{N_K} \bigg)
	\end{aligned}
\]


\[
	\begin{aligned}
	   \bigg (W\, ,\, \{i \, (t_j)\}_{j=1}^{N_K} \bigg) \, \overbrace{\leadsto}^{\texttt{TickPathMoments}} \, \Big (\, i_{\mu}, \sigma_{\texttt{RV}}\Big)
	\end{aligned}
\]

\[
	\begin{aligned}
		\bigg (N_K, \Big\{ (i_K, \sigma (i_K), \mu (i_K))\Big\}_{j=1}^{N_K} \bigg)
		\, \overbrace{\leadsto}^{\texttt{LiquidityKernel}} \,
		\Big(
			\big(\Gamma_{\varphi},\; m_{\Gamma}\big),\;
			\ell,\;
			L(i_K),\;
			L(\Gamma_i)
		\Big)
	\end{aligned}
\]

\[
	\begin{aligned}
		\Big(
			\big(\Gamma_{\varphi},\; m_{\Gamma}\big),\;
			\ell,\;
			L(i_K),\;
			L(\Gamma_i),\;
			g
		\Big)
		\, \overbrace{\leadsto}^{\texttt{StripLengthFromGammaBudget}} \,
		\big(\iota\big)
	\end{aligned}
\]

\[
	\begin{aligned}
		\big(G(\iota),\;\sigma_{\texttt{RV}}\big)
		\, \overbrace{\leadsto}^{\texttt{NoFeeVarianceClaim}} \,
		\pi^{\sigma}_{\text{no fee}}
		\quad=\quad G(\iota)\,\sigma_{\texttt{RV}}^{2}
	\end{aligned}
\]


\[
	\begin{aligned}
		\{i \, (t_j)\}_{j=1}^{N_K} \, \, \overbrace{\leadsto}^{\texttt{CEV.TickPath.broadcast\_tick\_path}} \, \texttt{Tx} \\
		\\
		\texttt{Tx}	\, \leadsto \, W \\
		\\
		\Big ( W \, (\texttt{Tx})\, , \,\{i \, (t_j)\}_{j=1}^{N_K} \, \Big) \, \overbrace{\leadsto}^{\texttt{TickPathMoments}} \, \Big (\, i_{\mu}, \sigma_{\texttt{RV}}\Big)
	\end{aligned}
\]	




.spec/
   behavior/
       observe {
            signal
            realizedVariance
			realizedPayoff
       }

       input {
	   inputVariance
	   DirectionalDemand
	   ConvexityDemand
	   Exposure
        }

filter {

}
