# Mathematical semantics regression

Inline entropy: $H(X)=-\sum_x p(x)\log p(x)$.

Parenthesized inline limit: \(\lim_{x\to0}\frac{\sin x}{x}\).

Conditional entropy:

$$
H(X|Y)=-\sum_y p(y)\sum_x p(x|y)\log p(x|y)
$$

Mutual information and probability: $I(X;Y)=H(X)-H(X|Y)$ and $P(A|B)=\frac{P(A\cap B)}{P(B)}$.

- Product in a list item: $\prod_{k=1}^{m}p_k$.
- Average in a list item: $\bar d=\frac{1}{N-1}\sum_{i=1}^{N-1}d_i$.

\[
h=\lim_{n\to\infty}\frac{1}{n}H(X_1,\ldots,X_n)
\]

$$
H^2=\frac{1}{N-1}\sum_{i=1}^{N-1}(d_i-\bar d)^2
$$

$$
\int_0^1 f(x)\,dx
$$

$$
\int_{-\infty}^{+\infty}f(x)\,dx
$$

$$
\iint_D f(x,y)\,dx\,dy
$$

$$
\sum_{i=1}^{N}\sum_{j=1}^{M}a_{ij}
$$

Variance: $\sigma^2=\frac{1}{N}\sum_{i=1}^{N}(x_i-\bar x)^2$.

Matrix:

$$
\begin{pmatrix}1&2\\3&4\end{pmatrix}
$$

Cases:

$$
\begin{cases}x^2&x\geq0\\-x&x<0\end{cases}
$$

| Context | Native formula |
| --- | --- |
| table sum | $\sum_{i=1}^{N}x_i$ |
| table limit | $\lim_{n\to\infty}f_n(x)$ |
