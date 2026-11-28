
from datetime import date

from database.connection import (
    get_connection,
    initialize_database,
)


def seed_database():
    with get_connection() as conn:

        # 1. Register Morocco
        conn.execute("""
            INSERT OR IGNORE INTO countries
                (name, iso_code, region)
            VALUES (?, ?, ?)
        """, ("Morocco", "MAR", "North Africa"))

        country_id = conn.execute("""
            SELECT id FROM countries
            WHERE iso_code = 'MAR'
        """).fetchone()["id"]

        # 2. Register intelligence sources
        sources = [
            (
                "OCP Industrial Operations",
                "OCP Group",
                "https://www.ocpgroup.ma/en/what-we-do/industrial-operations",
                "corporate_disclosure",
            ),
            (
                "OCP Slurry Pipeline Commissioning",
                "OCP Group",
                "https://www.ocpgroup.ma/en/commissioning-slurry-pipeline-connecting-khouribga-jorf-lasfar",
                "corporate_disclosure",
            ),
            (
                "OCP 2014 Annual Report",
                "OCP Group",
                "https://www.ocpgroup.ma/sites/default/files/media/2025-01/RAPPORT_Activite_2014_1.pdf",
                "annual_report",
            ),
        ]

        for title, publisher, url, source_type in sources:
            conn.execute("""
                INSERT OR IGNORE INTO sources
                    (title, publisher, url,
                     source_type, accessed_date)
                VALUES (?, ?, ?, ?, ?)
            """, (
                title, publisher, url,
                source_type, date.today().isoformat()
            ))

        source_ids = {
            row["title"]: row["id"]
            for row in conn.execute(
                "SELECT id, title FROM sources"
            )
        }

        industrial_source = source_ids[
            "OCP Industrial Operations"
        ]

        pipeline_source = source_ids[
            "OCP Slurry Pipeline Commissioning"
        ]

        annual_report = source_ids[
            "OCP 2014 Annual Report"
        ]

        # 3. Register OCP Group
        conn.execute("""
            INSERT OR IGNORE INTO companies
                (name, country_id, company_type,
                 website, description, source_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            "OCP Group",
            country_id,
            "Integrated phosphate producer",
            "https://www.ocpgroup.ma",
            "Phosphate mining, processing and "
            "fertilizer manufacturing company.",
            industrial_source,
        ))

        company_id = conn.execute("""
            SELECT id FROM companies
            WHERE name = 'OCP Group'
        """).fetchone()["id"]

        # 4. Register strategic assets
        assets = [
            (
                "Khouribga mining basin",
                "mining",
                "Khouribga",
                "Phosphate extraction and enrichment.",
                industrial_source,
            ),
            (
                "Khouribga-Jorf Lasfar slurry pipeline",
                "pipeline",
                "Khouribga to Jorf Lasfar",
                "Phosphate slurry transportation network.",
                pipeline_source,
            ),
            (
                "Jorf Lasfar industrial complex",
                "processing",
                "Jorf Lasfar",
                "Phosphoric acid and fertilizer production.",
                industrial_source,
            ),
            (
                "Jorf Lasfar port",
                "port",
                "Jorf Lasfar",
                "Export infrastructure for phosphate products.",
                industrial_source,
            ),
            (
                "Casablanca port",
                "port",
                "Casablanca",
                "Export route for unprocessed phosphate rock.",
                industrial_source,
            ),
        ]

        asset_ids = {}

        for name, kind, location, description, source in assets:
            conn.execute("""
                INSERT OR IGNORE INTO assets
                    (name, asset_type, country_id,
                     location, description, source_id,
                     verification_status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                name, kind, country_id,
                location, description, source,
                "unverified",
            ))

            asset_ids[name] = conn.execute("""
                SELECT id FROM assets
                WHERE name = ?
                AND country_id = ?
                AND asset_type = ?
            """, (name, country_id, kind)).fetchone()["id"]

        # 5. Register OCP-operated infrastructure
        operated_assets = [
            "Khouribga mining basin",
            "Khouribga-Jorf Lasfar slurry pipeline",
            "Jorf Lasfar industrial complex",
        ]

        for name in operated_assets:
            asset_id = asset_ids[name]

            conn.execute("""
                INSERT INTO asset_operators
                    (asset_id, company_id, source_id)
                SELECT ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM asset_operators
                    WHERE asset_id = ?
                    AND company_id = ?
                )
            """, (
                asset_id, company_id,
                industrial_source,
                asset_id, company_id,
            ))

        # 6. Register supply chain relationships
        relationships = [
            (
                "Khouribga mining basin",
                "Khouribga-Jorf Lasfar slurry pipeline",
                "supplies",
                "Phosphate slurry",
                None,
            ),
            (
                "Khouribga-Jorf Lasfar slurry pipeline",
                "Jorf Lasfar industrial complex",
                "delivers",
                "Phosphate slurry",
                "pipeline",
            ),
            (
                "Jorf Lasfar industrial complex",
                "Jorf Lasfar port",
                "supplies",
                "Processed phosphate products",
                None,
            ),
            (
                "Khouribga mining basin",
                "Casablanca port",
                "supplies",
                "Phosphate rock",
                "rail",
            ),
        ]

        for origin, destination, kind, material, mode in relationships:
            origin_id = asset_ids[origin]
            destination_id = asset_ids[destination]

            conn.execute("""
                INSERT INTO asset_relationships
                    (from_asset_id, to_asset_id,
                     relationship_type, material,
                     transport_mode, source_id)
                SELECT ?, ?, ?, ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM asset_relationships
                    WHERE from_asset_id = ?
                    AND to_asset_id = ?
                    AND relationship_type = ?
                    AND material = ?
                )
            """, (
                origin_id, destination_id,
                kind, material, mode,
                industrial_source,
                origin_id, destination_id,
                kind, material,
            ))

        # 7. Register historical pipeline measurements
        pipeline_id = asset_ids[
            "Khouribga-Jorf Lasfar slurry pipeline"
        ]

        observations = [
            ("total_network_length", 235),
            ("main_pipeline_length", 187),
            ("secondary_pipeline_length", 48),
        ]

        for metric, value in observations:
            conn.execute("""
                INSERT INTO observations
                    (asset_id, metric, value, unit,
                     period_end, source_id,
                     verification_status, notes)
                SELECT ?, ?, ?, ?, ?, ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM observations
                    WHERE asset_id = ?
                    AND metric = ?
                    AND source_id = ?
                )
            """, (
                pipeline_id,
                metric,
                value,
                "km",
                "2014-12-31",
                annual_report,
                "unverified",
                "Infrastructure reported in 2014.",
                pipeline_id,
                metric,
                annual_report,
            ))

        # 8. Display database record counts
        tables = [
            "countries",
            "companies",
            "sources",
            "assets",
            "asset_operators",
            "asset_relationships",
            "observations",
        ]

        print("\nTRIPWIRE intelligence dataset\n")

        for table in tables:
            count = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count}")

    print("\nSeed completed successfully.")


if __name__ == "__main__":
    initialize_database()
    seed_database()
