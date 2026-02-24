from models import SensorData, DecisionLog
from typing import Dict, Any

class SmartBedCausalVariable:
    """Represents a node in our Causal DAG."""
    def __init__(self, name: str, value: Any = None):
        self.name = name
        self.value = value
        self.causes = []

    def set_value(self, value):
        self.value = value

class CausalInferenceEngine:
    def __init__(self):
        # We implicitly define the DAG through the inference logic flow
        pass

    def evaluate(self, sensors: SensorData) -> DecisionLog:
        # 1. Ingest Sensor Nodes (Root)
        # Directly mapped from sensors object
        
        # 2. Inferred Nodes (Intermediate Layer)
        
        # --- Pre-Fall Intent Logic (Scenario A & C) ---
        unsafe_height = sensors.bed_height_cm > 60  # Threshold provided in prompt examples varies, using 60 as safe limit based on 70 being unsafe
        intent_exit = (sensors.posture in ["SittingUp", "EdgeSitting"]) and (sensors.rail_state == "Down")
        
        pre_fall_risk = False
        if intent_exit and unsafe_height and sensors.weight_kg > 10: # Weight > 10 confirms presence
             pre_fall_risk = True

        # --- Physiological State (Scenario B) ---
        # High HR threshold
        high_hr = sensors.hr_bpm > 100
        
        distress_state = "Normal"
        if high_hr:
            if sensors.motion_activity in ["None", "Low"]:
                distress_state = "SilentDistress" # Sepsis/Pain/Cardiac
            else:
                distress_state = "Agitation" # Exertion
        
        # --- Environmental Context (Scenario C - Fever vs Heat) ---
        high_body_temp = sensors.body_temp_c > 37.5
        heat_stress_env = (sensors.room_temp_c > 28) or (sensors.humidity_percent > 70)
        
        infection_risk = False
        env_alert = False
        
        if high_body_temp:
            if heat_stress_env:
                env_alert = True
            else:
                infection_risk = True

        # --- Skin Integrity (Pressure Injury Risk - MAISY Model) ---
        immobility_min = sensors.immobility_duration_hours * 60
        posture = sensors.posture
        
        pressure_risk_level = "NONE"
        if immobility_min >= 150:
            pressure_risk_level = "CRITICAL"
        elif immobility_min >= 120:
            pressure_risk_level = "HIGH"
        elif immobility_min >= 90:
            pressure_risk_level = "MEDIUM"
        elif immobility_min >= 60:
            pressure_risk_level = "LOW"
            
        POSTURE_RISK_ZONES = {
            "Supine": "Sacrum, Heels, Occiput, Shoulder blades, Elbows",
            "LeftLateral": "Left hip (trochanter), Left ear, Left shoulder, Left ankle, Left knee",
            "RightLateral": "Right hip (trochanter), Right ear, Right shoulder, Right ankle, Right knee",
            "Prone": "Toes & metatarsals, Knees (patella), Iliac crests, Nose & forehead, Chest",
            "SemiFowler": "Sacrum (shear forces), Heels, Ischial tuberosities, Popliteal area"
        }
        
        at_risk_zones = POSTURE_RISK_ZONES.get(posture, "General pressure points")

        # 3. Decision Logic (Leaf Nodes) - Priority Handling
        
        decision = "SILENT_MONITOR"
        message = "Monitoring patient state. All vital signs normal."
        logic = {}
        confidence = 0.90 # Baseline

        # Priority 1: Critical Clinical (Silent Distress)
        if distress_state == "SilentDistress":
            decision = "CRITICAL_CLINICAL_ALERT"
            message = "Physiological mismatch: High HR with zero physical exertion suggests internal distress (Pain/Sepsis/Cardiac)."
            logic = {
                "primary_trigger": "High_HR_No_Motion",
                "confirmatory_signal": "Motion_Low",
                "context_modifier": "Vitals_Mismatch"
            }
            confidence = 0.98

        # Priority 2: Pre-Fall (Preventative) - Overrides others if imminent
        elif pre_fall_risk:
            decision = "PREVENTATIVE_ALERT"
            message = f"Unsafe exit intent detected. Bed high ({sensors.bed_height_cm}cm) + Rails detected down + Sitting. Risk Imminent."
            logic = {
                "primary_trigger": "Intent_Exit_Posture",
                "confirmatory_signal": "Bed_Height_Unsafe",
                "context_modifier": "Rail_Down"
            }
            confidence = 0.99

        # Priority 3: Infection Risk
        elif infection_risk:
            decision = "INFECTION_RISK"
            message = f"Body temp ({sensors.body_temp_c}C) is elevated despite comfortable room environment. Likely clinical fever."
            logic = {
                "primary_trigger": "High_Body_Temp",
                "confirmatory_signal": "Room_Temp_Normal",
                "context_modifier": "Env_Check"
            }
            confidence = 0.92

        # Priority 4: Environmental Alert
        elif env_alert:
            decision = "ENVIRONMENTAL_ALERT"
            message = "Patient hyperthermia correlates with high ambient temperature/humidity. Adjust AC."
            logic = {
                "primary_trigger": "High_Body_Temp",
                "confirmatory_signal": "Room_Temp_High",
                "context_modifier": "Heat_stress_correlation"
            }
            confidence = 0.88

        # Priority 4b: High Ambient Temp (Preventative) - Room is hot but patient ok (yet)
        elif heat_stress_env and not high_body_temp:
            decision = "ENVIRONMENTAL_WARNING"
            message = f"Room conditions uncomfortable (Temp > 28C or Humidity > 70%). Risk of heat stress."
            logic = {
                "primary_trigger": "High_Room_Temp_or_Humidity",
                "confirmatory_signal": "Body_Temp_Normal",
                "context_modifier": "Preventative_Env_Check"
            }
            confidence = 0.75

            
        # Priority 6: Agitation (Warning)
        elif distress_state == "Agitation":
            decision = "WARNING"
            message = "HR elevation correlates with physical activity. Check patient comfort."
            logic = {
                "primary_trigger": "High_HR",
                "confirmatory_signal": "Motion_High",
                "context_modifier": "Exertion_Match"
            }
            confidence = 0.80 

        # Priority 7: Edge Sitting (Monitor)
        elif sensors.posture == "EdgeSitting" and not pre_fall_risk:
            decision = "MONITORING_EDGE_SITTING"
            message = "Optical confirms sitting position. Bed height is safe. Monitoring."
            logic = {
                "primary_trigger": "Pose_EdgeSit",
                "confirmatory_signal": "Bed_Height_Safe",
                "context_modifier": "Weight_Stable"
            }

        return DecisionLog(
            decision_output=decision,
            confidence_score=confidence,
            logic_chain=logic,
            human_readable_message=message
        )
