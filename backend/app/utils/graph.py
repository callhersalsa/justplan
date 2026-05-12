from __future__ import annotations

from collections import deque
from datetime import datetime
from typing import Dict, List, Set

from app.utils import date_utils
from app.utils import logging as log_utils

AdjacencyList = Dict[str, List[str]]

logger = log_utils.get_agent_logger("Graph")


def build_adjacency_list(
    dependencies: List[dict],
) -> AdjacencyList:

    graph: AdjacencyList = {}

    for dep in dependencies:

        if not isinstance(dep, dict):
            logger.warning(
                f"Invalid dependency row: {dep}"
            )
            continue

        pred = dep.get("predecessor_task_id")
        succ = dep.get("successor_task_id")

        if not pred or not succ:
            continue

        graph.setdefault(pred, [])

        if succ not in graph[pred]:
            graph[pred].append(succ)

    logger.info(
        f"Built adjacency list with {len(graph)} nodes."
    )

    return graph


def bfs_downstream(
    task_id: str,
    graph: AdjacencyList,
) -> List[str]:

    if not task_id or not graph:
        return []

    visited: Set[str] = {task_id}
    queue = deque([task_id])

    while queue:

        node = queue.popleft()

        for neighbor in graph.get(node, []):

            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

    visited.discard(task_id)

    if len(visited) > 10:

        logger.warning(
            f"High Impact chain detected from "
            f"{task_id}: {len(visited)} downstream tasks."
        )

    else:

        logger.info(
            f"Downstream traversal from "
            f"{task_id} reached {len(visited)} tasks."
        )

    return list(visited)


def dfs_downstream(
    task_id: str,
    graph: AdjacencyList,
) -> List[str]:

    if not task_id or not graph:
        return []

    visited: Set[str] = set()

    def dfs(node: str):

        for neighbor in graph.get(node, []):

            if neighbor not in visited:
                visited.add(neighbor)
                dfs(neighbor)

    dfs(task_id)

    logger.info(
        f"DFS downstream from "
        f"{task_id}: {len(visited)} tasks."
    )

    return list(visited)


def invert_graph(
    graph: AdjacencyList,
) -> AdjacencyList:

    inverted: Dict[str, Set[str]] = {}

    for src, targets in graph.items():

        for target in targets:

            inverted.setdefault(target, set())
            inverted[target].add(src)

    logger.debug(
        f"Inverted graph built: {len(inverted)} nodes."
    )

    return {
        k: list(v)
        for k, v in inverted.items()
    }


def bfs_upstream(
    task_id: str,
    graph: AdjacencyList,
) -> List[str]:

    if not task_id or not graph:
        return []

    inverted = invert_graph(graph)

    visited: Set[str] = {task_id}
    queue = deque([task_id])

    while queue:

        node = queue.popleft()

        for neighbor in inverted.get(node, []):

            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

    visited.discard(task_id)

    logger.info(
        f"Upstream traversal from "
        f"{task_id}: {len(visited)} tasks found."
    )

    return list(visited)


def has_cycle(
    new_predecessor: str,
    new_successor: str,
    graph: AdjacencyList,
) -> bool:

    if not new_predecessor or not new_successor:
        return False

    if new_predecessor == new_successor:

        logger.warning(
            f"Self cycle detected on task "
            f"{new_predecessor}"
        )

        return True

    downstream = bfs_downstream(
        new_successor,
        graph,
    )

    if new_predecessor in downstream:

        logger.warning(
            f"Cycle detected: adding "
            f"{new_predecessor}->{new_successor} "
            f"would create a loop."
        )

        return True

    logger.info(
        f"No cycle detected between "
        f"{new_predecessor} and {new_successor}."
    )

    return False


def count_downstream(
    task_id: str,
    graph: AdjacencyList,
) -> int:

    count = len(
        bfs_downstream(task_id, graph)
    )

    logger.debug(
        f"Task {task_id} has "
        f"{count} downstream tasks."
    )

    return count


def get_leaf_tasks(
    graph: AdjacencyList,
) -> List[str]:

    if not graph:
        return []

    all_targets = set()

    for targets in graph.values():
        all_targets.update(targets)

    leaf_tasks = [
        node
        for node in all_targets
        if node not in graph
    ]

    logger.info(
        f"Detected {len(leaf_tasks)} leaf tasks."
    )

    return leaf_tasks


def get_critical_path_tasks(
    graph: AdjacencyList,
    task_durations: Dict[str, int],
) -> List[str]:

    if not graph:
        return []

    longest_path: List[str] = []
    longest_duration = 0

    def dfs(
        node: str,
        path: List[str],
        total: int,
    ):

        nonlocal longest_path
        nonlocal longest_duration

        if total > longest_duration:
            longest_duration = total
            longest_path = path.copy()

        for nxt in graph.get(node, []):

            dur = task_durations.get(nxt, 1)

            dfs(
                nxt,
                path + [nxt],
                total + dur,
            )

    for node in graph:

        start_duration = task_durations.get(node, 1)

        dfs(
            node,
            [node],
            start_duration,
        )

    logger.info(
        f"Critical path length: "
        f"{len(longest_path)} tasks "
        f"({longest_duration} days) "
        f"→ {longest_path}"
    )

    return longest_path


def calculate_impact_dates(
    task_id: str,
    delay_days: int,
    graph: AdjacencyList,
    schedule_data: Dict[str, datetime],
) -> Dict[str, datetime]:

    if not task_id or not graph:
        return {}

    if delay_days <= 0:
        return {}

    impacted: Dict[str, datetime] = {}

    downstream = bfs_downstream(
        task_id,
        graph,
    )

    for tid in downstream:

        base_date = schedule_data.get(tid)

        if not base_date:
            continue

        new_date = date_utils.add_working_days(
            base_date,
            delay_days,
        )

        impacted[tid] = new_date

    logger.info(
        f"Impact projection for "
        f"{task_id}: {len(impacted)} tasks updated."
    )

    return impacted