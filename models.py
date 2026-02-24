from pydantic import BaseModel, Field
from typing import Optional, Literal, Dict
from datetime import datetime

class SensorData(BaseModel):
    # mmWave
    hr_bpm: int = Field(..., description="Heart Rate in BPM")
    age: int = Field(65, description="Patient Age")
    motion_activity: Literal["None", "Low", "High"] = Field(..., description="Detected motion level")
    
    # Optical
    posture: Literal["Lying", "SittingUp", "EdgeSitting", "Unknown", "Supine", "LeftLateral", "RightLateral", "Prone", "SemiFowler"] = Field(..., description="Patient posture")
    rail_state: Literal["Up", "Down"] = Field(..., description="Bed rail status")
    
    # Bed State
    bed_height_cm: float = Field(..., description="Bed height in cm")
    
    # Weight
    weight_kg: float = Field(..., description="Total weight on bed")
    weight_stable: bool = Field(True, description="Is weight reading stable?")
    
    # Body Temp
    body_temp_c: float = Field(..., description="Patient body temperature")
    
    # Environmental
    room_temp_c: float = Field(..., description="Room air temperature")
    humidity_percent: float = Field(..., description="Relative humidity %")
    
    # Time
    immobility_duration_hours: float = Field(0.0, description="Time without significant movement")

class DecisionLog(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))
    decision_output: Literal["ALERT", "WARNING", "SILENT_MONITOR", "CRITICAL_CLINICAL_ALERT", "PREVENTATIVE_ALERT", "INFECTION_RISK", "ENVIRONMENTAL_ALERT", "SKIN_INTEGRITY_ALERT", "MONITORING_EDGE_SITTING", "ENVIRONMENTAL_WARNING", "LOW_PRESSURE_RISK", "MEDIUM_PRESSURE_RISK", "HIGH_PRESSURE_RISK", "CRITICAL_PRESSURE_RISK"]
    confidence_score: float
    logic_chain: Dict[str, str]
    human_readable_message: str
