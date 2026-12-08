from fastapi import APIRouter

from app.database import (
    enriched_collection,
    correlation_collection
)

from app.engines.correlator import (
    correlate_events
)

router = APIRouter()


# @router.post("/")
# def run_correlation():
#
#     logs = list(
#         enriched_collection.find(
#             {},
#             {"_id": 0}
#         )
#     )
#
#     findings = correlate_events(logs)
#
#     inserted = 0
#
#     for finding in findings:
#
#         correlation_collection.insert_one(
#             finding
#         )
#
#         inserted += 1
#
#     return {
#         "status": "success",
#         "correlations_created":
#             inserted
#     }

@router.post("/")
def run_correlation():

    logs = list(
        enriched_collection.find(
            {},
            {"_id": 0}
        )
    )

    findings = correlate_events(logs)

    inserted = 0

    for finding in findings:

        correlation_type = finding["correlation_type"]

        if correlation_type == "repeated_attack_pattern":

            existing = correlation_collection.find_one({
                "correlation_type":
                    "repeated_attack_pattern",

                "event_type":
                    finding["event_type"]
            })

        elif correlation_type == "critical_asset_cluster":

            existing = correlation_collection.find_one({
                "correlation_type":
                    "critical_asset_cluster",

                "affected_assets":
                    {
                        "$all":
                            finding["affected_assets"]
                    }
            })

        else:

            existing = None

        if existing is None:

            correlation_collection.insert_one(
                finding
            )

            inserted += 1

    return {
        "status": "success",
        "correlations_created":
            inserted
    }


@router.get("/")
def get_correlations():

    findings = list(
        correlation_collection.find(
            {},
            {"_id": 0}
        )
    )

    return {
        "count": len(findings),
        "data": findings
    }