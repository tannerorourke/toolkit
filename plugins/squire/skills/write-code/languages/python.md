# Python

Routes here: `.py` files and notebook cells, anywhere.

- The top-of-file comment is the module docstring: intent, then the commands that run it, one per line.
- A function docstring is one line. Multi-line only for a public entry point with a non-obvious contract or failure modes.
- Comment blocks are contiguous `#` lines; the second line of a `# --` comment indents to align under the text.
- This plugin's `scripts/comment_check.py` hook blocks the hard ceilings (45 words, 4 sentences, 4 lines per block; 60 docstring words; banners; step numbers; restatements) on every `.py` write, after the edit lands. The profile key `comment_check_roots` in `~/.claude/toolkit/profile.json` narrows it to the folders listed. A block returns the findings; shorten the flagged comments rather than deleting them.

## Worked example

Written long:

```python
# Attention is permutation equivariant, so without a positional term the block
# reads the look-back window as an unordered bag of days: the same ten days in
# any order produce an identical output. Fire weather is a sequence -- a drying
# trend, a wind buildup, rain three days ago versus rain yesterday -- and none
# of that survives an order-blind pooling. A learned per-day embedding added to
# the residual stream restores day identity.
```

Rewritten:

```python
# -- Learned positional embedding: Fire weather is a sequence, none of that
#    survives an order-blind pooling. Attention is permutation equivariant, so
#    without a positional term the look-back window is an unordered bag of days.
```

70 words to 33, by three cuts:

1. **Lead with the label.** *Learned positional embedding* names the thing in three words; the long version withholds its subject until the last sentence.
2. **Delete the illustration.** *A drying trend, a wind buildup, rain three days ago versus rain yesterday* is four examples of "sequence".
3. **Delete the restatement.** *The same ten days in any order produce an identical output* is the definition of *permutation equivariant*, written twice.

The target density:

```python
def encode(self, x: Tensor, mask: Tensor) -> tuple[Tensor, Tensor]:
    h = self.embed(x) * math.sqrt(self.d_model)
    h = self.blocks(h, key_padding_mask=~mask)

    # -- mean over valid positions only; padded steps carry stale embeddings
    #    that shift the encounter centroid toward the pad token
    denom = mask.sum(-1, keepdim=True).clamp(min=1)
    z_enc = (h * mask.unsqueeze(-1)).sum(-2) / denom

    return z_enc, h
```

One comment, 19 words, on the one decision the code cannot explain: the mask is applied before the mean. `self.embed(x) * sqrt(d_model)` gets nothing.
