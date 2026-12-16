import warnings

import daft
import pytest


def test_auto_size():
    with daft.PGM() as pgm:
        pgm.add_node("node1", x=0.0, y=0.0)
        pgm.add_node("node2", x=1.0, y=0.0)
        pgm.add_edge("node1", "node2")
        pgm.render()


def test_manual_size():
    with daft.PGM(shape=[1, 1], origin=[0, 0]) as pgm:
        pgm.add_node("node1", x=0.0, y=0.0)
        pgm.add_node("node2", x=1.0, y=0.0)
        pgm.add_edge("node1", "node2")
        pgm.render()


def test_add_node():
    with daft.PGM() as pgm:
        pgm.add_node(node="node1", content="content1")
        assert "node1" in pgm._nodes
        assert pgm._nodes["node1"].content == "content1"


def test_add_node_class():
    with daft.PGM() as pgm:
        node = daft.Node(name="node2", content="node2", x=0, y=0)
        pgm.add_node(node)
        assert "node2" in pgm._nodes


def test_overlap_nodes():
    with daft.PGM() as pgm:
        pgm.add_node("node1", x=0, y=0)
        pgm.add_node("node2", x=0, y=0)
        pgm.add_edge("node1", "node2")
        with pytest.raises(daft.SameLocationError):
            pgm.render()


def test_add_edge():
    with daft.PGM() as pgm:
        pgm.add_node("node1")
        pgm.add_node("node2")
        pgm.add_edge(name1="node1", name2="node2")

        edge = pgm._edges[0]
        assert edge.node1 == pgm._nodes["node1"]
        assert edge.node2 == pgm._nodes["node2"]


def test_add_plate():
    with daft.PGM() as pgm:
        pgm.add_plate([0, 0, 1, 1])
        assert pgm._plates[0].rect == [0, 0, 1, 1]


def test_add_text():
    with daft.PGM() as pgm:
        pgm.add_text(x=0, y=0, label="text1")

        plate = pgm._plates[0]
        assert plate.rect == [0, 0, 0, 0]
        assert plate.label == "text1"


def test_pop_multiple():
    _dict = {"ec": "none", "edgecolor": "none"}
    with pytest.raises(TypeError):
        daft._pop_multiple(_dict, "none", "ec", "edgecolor")


def test_rectangle_axis_aligned_edges_no_warning():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", RuntimeWarning)
        with daft.PGM(dpi=150, alternate_style="outer") as pgm:
            pgm.add_node(
                "sb",
                "Start\nBalance",
                1,
                4,
                aspect=2.2,
                observed=True,
                plot_params={"facecolor": "cadetblue"},
            )
            pgm.add_node(
                "ba",
                "Bet\nAmount",
                1,
                3,
                aspect=2.2,
                shape="rectangle",
                plot_params={"facecolor": "thistle"},
            )
            pgm.add_node("w", "Winnings", 2.7, 3, aspect=2.2, alternate=True)
            pgm.add_edge("sb", "ba")
            pgm.add_edge("ba", "w")
            pgm.render()

    runtime_warnings = [
        w for w in caught if issubclass(w.category, RuntimeWarning)
    ]
    assert not runtime_warnings


def test_overlap_rectangle_nodes():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", RuntimeWarning)
        with daft.PGM() as pgm:
            pgm.add_node("node1", x=0, y=0, shape="rectangle")
            pgm.add_node("node2", x=0, y=0, shape="rectangle")
            pgm.add_edge("node1", "node2")
            with pytest.raises(daft.SameLocationError):
                pgm.render()

    runtime_warnings = [
        w for w in caught if issubclass(w.category, RuntimeWarning)
    ]
    assert not runtime_warnings


def test_rectangle_frontier_coords():
    with daft.PGM() as pgm:
        node = daft.Node("r", "r", x=1.0, y=1.0, aspect=2.0, shape="rectangle")
        edge = daft.Edge(node, node)
        ctx = pgm._ctx
        x1, y1 = ctx.convert(node.x, node.y)

        assert node.get_frontier_coord((x1, y1 + 2.0), ctx, edge) == (
            x1,
            y1 + 0.5,
        )
        assert node.get_frontier_coord((x1, y1 - 2.0), ctx, edge) == (
            x1,
            y1 - 0.5,
        )
        assert node.get_frontier_coord((x1 + 2.0, y1), ctx, edge) == (
            x1 + 1.0,
            y1,
        )
        assert node.get_frontier_coord((x1 - 2.0, y1), ctx, edge) == (
            x1 - 1.0,
            y1,
        )
        assert node.get_frontier_coord((x1 + 2.0, y1 + 0.5), ctx, edge) == (
            x1 + 1.0,
            y1 + 0.25,
        )
