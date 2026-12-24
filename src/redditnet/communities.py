"""Communities and roles on a weighted backbone.

Leiden (Traag, Waltman and van Eck, 2019) with the RB configuration
quality function finds communities; a consensus over seeds follows
Lancichinetti and Fortunato (2012). Roles follow Guimera and Amaral
(2005): the participation coefficient and the within-community
degree z-score.
"""

import igraph as ig
import leidenalg
import numpy as np
from sklearn.metrics import adjusted_rand_score


def to_graph(weights):
    """Return an undirected igraph graph from a dense weight matrix."""
    i, j = np.nonzero(np.triu(weights, k=1))
    graph = ig.Graph(n=weights.shape[0], edges=list(zip(i, j, strict=True)))
    graph.es["weight"] = weights[i, j].tolist()
    return graph


def leiden(weights, resolution=1.0, seed=0):
    """Return one Leiden partition as an array of community labels."""
    graph = to_graph(weights)
    part = leidenalg.find_partition(
        graph,
        leidenalg.RBConfigurationVertexPartition,
        weights="weight",
        resolution_parameter=resolution,
        seed=seed,
        n_iterations=-1,
    )
    return np.asarray(part.membership)


def modularity(weights, labels, resolution=1.0):
    """Return the weighted modularity of a partition."""
    graph = to_graph(weights)
    return graph.modularity(
        labels.tolist(), weights="weight", resolution=resolution
    )


def consensus(weights, resolution=1.0, seeds=20, threshold=0.5, rounds=10):
    """Return a consensus partition over Leiden runs with many seeds.

    Each round runs Leiden with every seed, builds the share of runs in
    which each pair falls together, drops shares below ``threshold``
    and repeats on that matrix until all runs agree.

    Parameters
    ----------
    weights : numpy.ndarray
        Symmetric weight matrix.
    resolution : float
        Leiden resolution.
    seeds : int
        Runs per round.
    threshold : float
        Smallest co-assignment share kept.
    rounds : int
        Round limit.

    Returns
    -------
    labels : numpy.ndarray
        Consensus community of each node.
    runs : list of numpy.ndarray
        The partitions of the first round, on the original weights.
    """
    runs = [leiden(weights, resolution, s) for s in range(seeds)]
    current, parts = weights, runs
    for _ in range(rounds):
        together = np.mean([p[:, None] == p[None, :] for p in parts], axis=0)
        np.fill_diagonal(together, 0.0)
        if all(adjusted_rand_score(parts[0], p) == 1.0 for p in parts):
            break
        current = np.where(together >= threshold, together, 0.0)
        parts = [leiden(current, 1.0, s) for s in range(seeds)]
    return relabel(parts[0]), runs


def relabel(labels):
    """Renumber communities 0, 1, ... from largest to smallest."""
    values, counts = np.unique(labels, return_counts=True)
    order = values[np.argsort(-counts, kind="stable")]
    mapping = {int(v): k for k, v in enumerate(order)}
    return np.array([mapping[int(v)] for v in labels])


def shuffled_weights(weights, rng):
    """Return the same edges with their weights permuted."""
    i, j = np.nonzero(np.triu(weights, k=1))
    values = rng.permutation(weights[i, j])
    out = np.zeros_like(weights)
    out[i, j] = values
    out[j, i] = values
    return out


def rewired(weights, rng, swaps_per_edge=10):
    """Return a degree-preserving rewiring that keeps edge weights."""
    graph = to_graph(weights)
    m = graph.ecount()
    graph.rewire(n=swaps_per_edge * m)
    out = np.zeros_like(weights)
    edges = np.array(graph.get_edgelist())
    values = rng.permutation(weights[np.nonzero(np.triu(weights, k=1))])
    out[edges[:, 0], edges[:, 1]] = values[: len(edges)]
    out[edges[:, 1], edges[:, 0]] = values[: len(edges)]
    return out


def roles(weights, labels):
    """Return participation coefficient and within-community z.

    Both use weighted degree (strength). Nodes with no edges get a
    participation of 0; nodes alone in their community get z = 0.

    Returns
    -------
    participation : numpy.ndarray
        1 - sum over communities of (strength into c / strength) ** 2.
    z : numpy.ndarray
        Within-community strength standardised within its community.
    """
    k = len(np.unique(labels))
    onehot = np.eye(k)[labels]
    into = weights @ onehot  # strength from each node into each community
    strength = into.sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        share = np.where(strength[:, None] > 0, into / strength[:, None], 0)
    participation = np.where(strength > 0, 1.0 - (share**2).sum(axis=1), 0.0)
    inside = into[np.arange(len(labels)), labels]
    z = np.zeros(len(labels))
    for c in range(k):
        members = labels == c
        sd = inside[members].std()
        if members.sum() > 1 and sd > 0:
            z[members] = (inside[members] - inside[members].mean()) / sd
    return participation, z
