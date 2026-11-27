# 数据之镜：公式与表格基准

本文用于验证中文正文、Markdown 表格、公式和多行公式在同一文档中的结构边界。

| 指标 | 表达式 | 说明 |
| --- | --- | --- |
| 能量 | $E=mc^2$ | 可编辑行内公式 |
| 注意力 | $\text{Attention}(Q,K,V)=\text{softmax}(QK^\top)V$ | 表格内文本与公式 |
| 常数 | $\alpha=\frac{e^2}{4\pi\varepsilon_0\hbar c}$ | Unicode 与 LaTeX 混排 |

物理常数：\alpha=\frac{e^2}{4\pi\varepsilon_0\hbar c}。

$$
\begin{aligned}
\text{Attention}(Q,K,V) &= \text{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V \\
\hat{x} &= \frac{x-\mu}{\sqrt{\sigma^2+\epsilon}}
\end{aligned}
$$

| 多行单元格 | 内容 |
| --- | --- |
| 说明 | 第一行<br>$\theta_{t+1}=\theta_t-\eta\nabla_\theta\mathcal{L}$ |

公式后解释文本必须保持为独立段落。
