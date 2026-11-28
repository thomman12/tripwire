
import pandas as pd
import streamlit as st

from config import APP_NAME, APP_VERSION
from database.connection import get_connection


st.set_page_config(
    page_title="TRIPWIRE | Global Intelligence",
    page_icon="🌐",
    layout="wide",
)


def load_data(query):
    with get_connection() as conn:
        return pd.read_sql_query(query, conn)


# Sidebar
st.sidebar.title("TRIPWIRE")
st.sidebar.caption("Strategic Resource Intelligence")

page = st.sidebar.radio(
    "Intelligence modules",
    [
        "Overview",
        "Country Intelligence",
        "Strategic Assets",
        "Supply Chain",
        "Corporate Intelligence",
        "Observations",
        "Intelligence Sources",
    ],
)

st.sidebar.divider()
st.sidebar.caption(f"Version {APP_VERSION}")


# Main header
st.title(APP_NAME)
st.caption("Global Phosphate Intelligence Platform")
st.divider()


if page == "Overview":

    st.header("Intelligence Overview")

    metrics = {
        "Countries": "countries",
        "Companies": "companies",
        "Strategic Assets": "assets",
        "Supply Connections": "asset_relationships",
        "Sources": "sources",
    }

    columns = st.columns(len(metrics))

    for column, (label, table) in zip(
        columns, metrics.items()
    ):
        result = load_data(
            f"SELECT COUNT(*) AS total FROM {table}"
        )

        column.metric(
            label,
            int(result.iloc[0]["total"]),
        )

    st.divider()

    st.subheader("Asset Distribution")

    distribution = load_data("""
        SELECT asset_type, COUNT(*) AS total
        FROM assets
        GROUP BY asset_type
        ORDER BY total DESC
    """)

    st.bar_chart(
        distribution.set_index("asset_type")
    )

    st.subheader("Research Coverage")

    st.info(
        "Current research focus: Morocco's "
        "phosphate supply chain."
    )

    st.caption(
        "Initial records are pending independent "
        "verification. Live monitoring is not yet enabled."
    )


elif page == "Country Intelligence":

    st.header("Country Intelligence")

    countries = load_data("""
        SELECT name, iso_code, region, notes
        FROM countries
        ORDER BY name
    """)

    st.dataframe(
        countries,
        hide_index=True,
        use_container_width=True,
    )


elif page == "Strategic Assets":

    st.header("Strategic Assets")

    assets = load_data("""
        SELECT
            a.name,
            a.asset_type,
            c.name AS country,
            a.location,
            a.operational_status,
            a.verification_status,
            a.description,
            s.url AS source
        FROM assets a
        JOIN countries c ON a.country_id = c.id
        LEFT JOIN sources s ON a.source_id = s.id
        ORDER BY a.name
    """)

    asset_types = ["All"] + sorted(
        assets["asset_type"].unique().tolist()
    )

    selected_type = st.selectbox(
        "Filter by asset type",
        asset_types,
    )

    if selected_type != "All":
        assets = assets[
            assets["asset_type"] == selected_type
        ]

    st.dataframe(
        assets,
        hide_index=True,
        use_container_width=True,
        column_config={
            "source": st.column_config.LinkColumn(
                "Evidence"
            )
        },
    )


elif page == "Supply Chain":

    st.header("Supply Chain Connections")

    relationships = load_data("""
        SELECT
            origin.name AS origin,
            destination.name AS destination,
            r.relationship_type,
            r.material,
            r.transport_mode,
            s.url AS source
        FROM asset_relationships r
        JOIN assets origin
            ON r.from_asset_id = origin.id
        JOIN assets destination
            ON r.to_asset_id = destination.id
        LEFT JOIN sources s
            ON r.source_id = s.id
    """)

    st.dataframe(
        relationships,
        hide_index=True,
        use_container_width=True,
        column_config={
            "source": st.column_config.LinkColumn(
                "Evidence"
            )
        },
    )

    st.subheader("Supply Chain Network")

    for row in relationships.itertuples():

        st.markdown(
            f"**{row.origin}** → "
            f"**{row.destination}**"
        )

        st.caption(
            f"Material: {row.material} | "
            f"Transport: "
            f"{row.transport_mode or 'Unknown'}"
        )

        st.divider()


elif page == "Corporate Intelligence":

    st.header("Corporate Intelligence")

    companies = load_data("""
        SELECT
            co.name,
            c.name AS country,
            co.company_type,
            co.description,
            co.website
        FROM companies co
        LEFT JOIN countries c
            ON co.country_id = c.id
    """)

    st.dataframe(
        companies,
        hide_index=True,
        use_container_width=True,
        column_config={
            "website": st.column_config.LinkColumn(
                "Website"
            )
        },
    )

    st.subheader("Asset Operators")

    operators = load_data("""
        SELECT
            a.name AS asset,
            c.name AS operator
        FROM asset_operators ao
        JOIN assets a ON ao.asset_id = a.id
        JOIN companies c ON ao.company_id = c.id
    """)

    st.dataframe(
        operators,
        hide_index=True,
        use_container_width=True,
    )


elif page == "Observations":

    st.header("Historical Observations")

    observations = load_data("""
        SELECT
            a.name AS asset,
            o.metric,
            o.value,
            o.unit,
            o.period_end,
            o.verification_status,
            o.notes,
            s.url AS source
        FROM observations o
        JOIN assets a ON o.asset_id = a.id
        JOIN sources s ON o.source_id = s.id
    """)

    st.dataframe(
        observations,
        hide_index=True,
        use_container_width=True,
        column_config={
            "source": st.column_config.LinkColumn(
                "Evidence"
            )
        },
    )


elif page == "Intelligence Sources":

    st.header("Intelligence Sources")

    sources = load_data("""
        SELECT
            title,
            publisher,
            source_type,
            published_date,
            accessed_date,
            url
        FROM sources
        ORDER BY publisher, title
    """)

    st.dataframe(
        sources,
        hide_index=True,
        use_container_width=True,
        column_config={
            "url": st.column_config.LinkColumn(
                "Original Source"
            )
        },
    )


st.divider()
st.caption(
    "TRIPWIRE | Independent Strategic Resource "
    "Intelligence Research Project"
)
