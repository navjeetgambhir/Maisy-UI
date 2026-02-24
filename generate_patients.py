import json
import random
from models import SensorData
from typing import List

def generate_patient_data() -> List[dict]:
    patients = []
    
    # Names
    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]

    # helper
    def make_patient(id, scenario, overrides):
        # Base Randomization for Diversity
        base_weight = round(random.uniform(50.0, 100.0), 1)
        base_height = round(random.uniform(40.0, 50.0), 1) # Safe range base
        base_temp = round(random.uniform(36.5, 37.2), 1)
        base_room = round(random.uniform(21.0, 23.0), 1)
        base_humid = round(random.uniform(40.0, 50.0), 1)
        age = random.randint(65, 95)
        
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        
        base = {
            "hr_bpm": random.randint(60, 80),
            "age": age,
            "motion_activity": "None",
            "posture": "Lying",
            "rail_state": "Up",
            "bed_height_cm": base_height,
            "weight_kg": base_weight,
            "weight_stable": True,
            "body_temp_c": base_temp,
            "room_temp_c": base_room,
            "humidity_percent": base_humid,
            "immobility_duration_hours": round(random.uniform(0.1, 4.0), 1)
        }
        base.update(overrides)
        return {"patient_id": f"PAT_{id:03d}", "patient_name": name, "scenario_tag": scenario, "sensor_data": base}

    # Generate 50 Patients
    
    # 1. Normals (15)
    for i in range(1, 16):
        patients.append(make_patient(i, "Normal_Sleep", {
            "motion_activity": "None",
            "posture": "Lying"
        }))

    # 2. Scenario A: Pre-Fall Intent (5)
    for i in range(16, 21):
        patients.append(make_patient(i, "Scenario_A_PreFall", {
            "bed_height_cm": round(random.uniform(70.0, 80.0), 1), # Unsafe
            "rail_state": "Down",
            "posture": "SittingUp",
            "hr_bpm": random.randint(90, 110) # Anxiety
        }))

    # 3. Scenario B1: Agitation (5)
    for i in range(21, 26):
        patients.append(make_patient(i, "Scenario_B_Agitation", {
            "hr_bpm": random.randint(110, 130),
            "motion_activity": "High",
            "posture": "Lying"  # Tossing
        }))

    # 4. Scenario B2: Silent Distress (5)
    for i in range(26, 31):
        patients.append(make_patient(i, "Scenario_B_SilentDistress", {
            "hr_bpm": random.randint(110, 130),
            "motion_activity": "None", # Still
            "posture": "Lying"
        }))

    # 5. Scenario C1: Infection (5)
    for i in range(31, 36):
        patients.append(make_patient(i, "Scenario_C_Infection", {
            "body_temp_c": round(random.uniform(38.0, 39.5), 1),
            "room_temp_c": round(random.uniform(21.0, 23.0), 1)
        }))

    # 6. Scenario C2: Heat Stress (5)
    for i in range(36, 41):
        patients.append(make_patient(i, "Scenario_C_HeatStress", {
            "body_temp_c": round(random.uniform(37.5, 38.2), 1),
            "room_temp_c": round(random.uniform(28.0, 32.0), 1),
            "humidity_percent": round(random.uniform(70.0, 90.0), 1)
        }))

    # 7. Scenario D: Ulcer Risk (5)
    for i in range(41, 46):
        patients.append(make_patient(i, "Scenario_D_UlcerRisk", {
            "humidity_percent": round(random.uniform(75.0, 95.0), 1),
            "immobility_duration_hours": round(random.uniform(2.5, 6.0), 1),
            "motion_activity": "None"
        }))
        
    # 8. Edge Sitting Safe (5)
    for i in range(46, 51):
        patients.append(make_patient(i, "Scenario_EdgeSitting_Safe", {
            "posture": "EdgeSitting",
            "bed_height_cm": round(random.uniform(35.0, 50.0), 1), # Safe
            "rail_state": "Down"
        }))

    return patients

if __name__ == "__main__":
    data = generate_patient_data()
    with open("Causal_Decision_Model_for_HealthCare_use.json", "w") as f:
        json.dump(data, f, indent=2)
    print("Generated 50 dummy patients.")
