
Let [\(W = (W_T, W_0)\)](@.spec/time/Window.spec/Window.md)

\[
	\begin{aligned}
		\sigma_K \, (\sigma_k, W) \, \equiv \, \sigma_k \, \mathbb{I}_{t:[W_0, W_T]}
	\end{aligned}
\]


Now, our goal is to define 
\[
	\begin{aligned}
		:: \, \sigma_K \, (\sigma_k, W) \, \mapsto \, \{i_k (0), i_k (1) , i_k(2), i_k (3)\}
	\end{aligned}
\]


> This intuitiviely connected as selecting poles on a control system as they can be regarded as independent directions on where the underlaying variance claim payoff will "move"


Now, let's start with a opinionated simple case. We have the full range

1.

\[
	\begin{aligned}
		\forall_{j:[0,3]} \, i_k(\Delta_i\, , \, j) \, \in \, [i_{\texttt{min}} (\Delta_i), i_{\texttt{max}} (\Delta_i)]
	\end{aligned}	
\]  (DONE)



2. Consider the following:

\[
	\begin{aligned}
		\iota_{\texttt{full-range}} \, (\Delta_i) = \lfloor \frac{\mid \, i_{\texttt{min}} (\Delta_i) \, - \,  i_{\texttt{max}} (\Delta_i)\, \mid}{\Delta_i} \rfloor
	\end{aligned}
\]  (DONE)


1. \(\iota^{\star} \, \leftarrow \, \iota_{\text{uniform}} = \frac{\iota_{\texttt{full-range}} \, (\Delta_i)}{4} \, \quad 1 < \iota^{\star} < \iota_{\texttt{full-range}} \, (\Delta_i) \) (DONE)

2. \(\iota\) is assigned to the width of the leg. (DONE)
3. 

\[
	\begin{aligned}
		        i_k(\Delta_i\, , \, j; \iota^{\star}) =  i_{\texttt{min}} (\Delta_i) \, + \, \iota^{\star} \, (j + 1)
	\end{aligned}
\]

5.\(\ell\, (i_k (j), \iota \, (j)) \)  is assigned to the optionRatio of the leg

6. first two are puts, the other two are calls
7. All are longs
8. what bout risk partners

9. Compare this with an ATM Straddle

10. Track payoff over the path



