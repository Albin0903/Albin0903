<picture>
  <source media="(max-width: 600px)" srcset="speed/small.svg">
  <img src="speed/wide.svg" width="100%" alt="Four seconds in real time. You read about 5 tokens a second. On my laptop, a 95B model writes 119, the same model editing a file writes 251, and a 35B model editing files for 8 agents writes 1,110.">
</picture>

I'm Albin Martin. I look for what makes large language models slow on a laptop, then I write the GPU code that fixes it.

Most of the time it is memory. Writing one token means reading gigabytes of weights, so you win by reading less, or by getting more tokens out of each read. That is why editing a file is so much faster than writing one: most of the answer is a copy, and a copy can be checked 64 tokens at a time.

**[RTX Spark Forge](https://github.com/Albin0903/rtx-spark-forge-v2)** is that work in one place: the engine, three models, how each square above was [measured](https://github.com/Albin0903/rtx-spark-forge-v2#benchmarks), and [where it does not help](https://github.com/Albin0903/rtx-spark-forge-v2/blob/main/docs/LIMITS.md).

Elsewhere, I fixed CUDA tests in [Basalt](https://github.com/jesdga95/basalt/pull/2085), and 11 of my Lean 4 contributions, found with AI agents and checked by the proof assistant, were merged into [open-math-agents](https://github.com/lefttosolve2/open-math-agents/pulls?q=is%3Apr+author%3AAlbin0903+is%3Amerged) and [pequalnp-proofs](https://github.com/open-goat/pequalnp-proofs/pull/63325).

You can reach me on [LinkedIn](https://www.linkedin.com/in/albin-martin-3252222a1/).
