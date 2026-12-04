
from pyvis.network import Network
from html import escape


def build_knowledge_graph(claims, results):

    graph = Network(
        height="600px",
        width="100%",
        bgcolor="#0B1120",
        font_color="#E2E8F0",
        directed=False,
        cdn_resources="in_line"
    )

    colors = {
        "POTENTIAL_CONTRADICTION": "#F43F5E",
        "CONTEXTUAL_DIFFERENCE": "#F59E0B",
        "SUPPORTING": "#22C55E",
        "INSUFFICIENT_EVIDENCE": "#64748B",
        "UNRELATED": "#334155"
    }

    sources = {}
    claim_nodes = {}

    for i, claim in enumerate(claims):

        source = claim["source"]

        if source not in sources:
            source_id = f"paper_{len(sources)}"
            sources[source] = source_id

            graph.add_node(
                source_id,
                label=source[:30],
                title=escape(source),
                shape="box",
                color="#6366F1",
                size=30
            )

        claim_id = f"claim_{i}"

        claim_nodes[
            (source, claim["claim"])
        ] = claim_id

        graph.add_node(
            claim_id,
            label=f"Claim {i + 1}",
            title=escape(claim["claim"]),
            color="#38BDF8",
            size=18
        )

        graph.add_edge(
            sources[source],
            claim_id,
            color="#475569"
        )

    for result in results:

        a = result["claim_a"]
        b = result["claim_b"]

        node_a = claim_nodes.get(
            (a["source"], a["claim"])
        )

        node_b = claim_nodes.get(
            (b["source"], b["claim"])
        )

        classification = result["classification"]

        if node_a and node_b:

            graph.add_edge(
                node_a,
                node_b,
                color=colors.get(
                    classification,
                    "#64748B"
                ),
                title=escape(
                    classification + ": " +
                    result.get("explanation", "")
                ),
                width=3,
                dashes=(
                    classification ==
                    "POTENTIAL_CONTRADICTION"
                )
            )

    graph.barnes_hut(
        gravity=-6000,
        central_gravity=0.3,
        spring_length=180,
        spring_strength=0.04,
        damping=0.09
    )

    return graph.generate_html()
