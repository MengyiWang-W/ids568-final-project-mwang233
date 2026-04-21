# src/ab_test/experiment_config.py

EXPERIMENT_CONFIG = {
    "experiment_name": "rag_chunking_ab_test",

    "variants": {
        "A": {
            "name": "baseline_small_chunk",
            "chunk_size": 256,
            "overlap": 50
        },
        "B": {
            "name": "improved_medium_chunk",
            "chunk_size": 512,
            "overlap": 80
        }
    },

    "traffic_split": {
        "A": 0.5,
        "B": 0.5
    },

    "metrics": [
        "latency",
        "success",
        "error"
    ]
}