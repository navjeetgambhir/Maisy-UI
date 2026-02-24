import json
import os
from typing import List
from models import SensorData, DecisionLog
from causal_engine import CausalInferenceEngine

# Configuration
INPUT_FILE = "Causal_Decision_Model_for_HealthCare_use.json"
OUTPUT_FILE = "Clinical_Decision_Logs.json"

def main():
    print(f"--- Smart Bed Causal Intelligence Simulation ---")
    
    # Check if input exists
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found. Please run generate_patients.py first.")
        return

    # Load Data
    with open(INPUT_FILE, "r") as f:
        patients = json.load(f)
    print(f"Loaded {len(patients)} patient records.")

    # Initialize Engine
    engine = CausalInferenceEngine()
    
    results = []
    
    # Process
    print("\nProcessing Patients...")
    for p in patients:
        p_id = p["patient_id"]
        scenario = p["scenario_tag"]
        raw_data = p["sensor_data"]
        
        try:
            # Validate Input
            sensor_input = SensorData(**raw_data)
            
            # Run Inference
            decision: DecisionLog = engine.evaluate(sensor_input)
            
            # Log Result
            result_entry = {
                "patient_id": p_id,
                "scenario": scenario,
                "input_summary": {
                    "HR": raw_data["hr_bpm"],
                    "Pose": raw_data["posture"],
                    "BedH": raw_data["bed_height_cm"]
                },
                "ai_output": decision.dict()
            }
            results.append(result_entry)
            
            # Print critical alerts to console for demo
            if decision.decision_output not in ["SILENT_MONITOR", "MONITORING_EDGE_SITTING"]:
                print(f"[{p_id}] {scenario} -> {decision.decision_output}: {decision.human_readable_message}")
                
        except Exception as e:
            print(f"Error processing {p_id}: {e}")

    # Save Results
    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\nSimulation Complete. Results saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
