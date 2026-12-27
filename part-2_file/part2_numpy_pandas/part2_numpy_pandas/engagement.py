"""NumPy engagement helpers for Part 2 (mirrors the notebook; no Python loops).

Engagement score weights (justified in README/notebook):
    score = 0.40 * norm_views + 0.35 * norm_likes + 0.25 * norm_comment_count
Views get the largest weight because reach is the primary trending signal;
likes are the strongest *active approval* signal per view, so they outweigh
raw comment volume, which is noisier (a comment can be negative, spammy, or
simply puzzled) and therefore gets the smallest weight.
"""
import numpy as np

W_VIEWS, W_LIKES, W_COMMENTS = 0.40, 0.35, 0.25


def safe_ratio(numerator, denominator):
    """Element-wise ratio; 0 wherever the denominator is 0 (no warnings)."""
    out = np.zeros_like(numerator, dtype=float)
    np.divide(numerator, denominator, out=out, where=denominator != 0)
    return out


def minmax_normalize(x):
    """(x - min) / (max - min) as float; all-zeros if the range is 0."""
    x = np.asarray(x, dtype=float)
    span = x.max() - x.min()
    if span == 0:
        return np.zeros_like(x)
    return (x - x.min()) / span


def engagement_score(views, likes, comments):
    """Weighted sum of min-max-normalized views/likes/comments (0..~1).

    like_ratio / comment_rate are computed by callers with safe_ratio();
    they are diagnostics, while the score itself uses the three normalized
    activity volumes so a video with huge reach but disabled ratings can
    still be scored.
    """
    return (W_VIEWS * minmax_normalize(views)
            + W_LIKES * minmax_normalize(likes)
            + W_COMMENTS * minmax_normalize(comments))
