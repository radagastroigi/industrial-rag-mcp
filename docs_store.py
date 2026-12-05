from dataclasses import dataclass

@dataclass(frozen=True)
class EngineeringDoc:
    doc_id: str
    equipment_code: str
    title: str
    content: str
    source_section: str

INDUSTRIAL_DOCS: list[EngineeringDoc] = [
    EngineeringDoc(
        doc_id="DOC-001",
        equipment_code="API-618-COMP",
        title="Reciprocating Gas Compressor High Discharge Temp (Code E-402B)",
        content=(
            "Alarm E-402B triggers when Stage-2 discharge temperature exceeds 135C. "
            "Primary causes: fouled fin-fan cooler tubes, leaking discharge valve plate, "
            "or high ambient intake above 45C. Immediate action: verify lube oil pressure "
            "above 3.5 bar and inspect Stage-2 suction/discharge valves."
        ),
        source_section="Compressor O&M Manual §4.2",
    ),
    EngineeringDoc(
        doc_id="DOC-002",
        equipment_code="AMINE-UNIT-04",
        title="Gas Sweetening Amine Contactor Foaming Mitigation",
        content=(
            "Sudden differential pressure spikes across the amine absorber indicate foaming "
            "from liquid hydrocarbon carryover. Inject 10 ppm silicone antifoam, check inlet "
            "filter-coalescer delta-P, and maintain lean amine temperature 5C above feed gas."
        ),
        source_section="Process Engineering SOP §7.1",
    ),
    EngineeringDoc(
        doc_id="DOC-003",
        equipment_code="PWR-GEN-5GW",
        title="Modular Data Center Power Package Vibration Alarm (Code VIB-901)",
        content=(
            "Alarm VIB-901 activates when bearing velocity exceeds 7.1 mm/s RMS on natural gas "
            "generator skids. Check shaft laser alignment, inspect flexible coupling elastomer, "
            "and verify skid foundation anchor torque before hot restart."
        ),
        source_section="Power Generation Field Guide §2.8",
    ),
    EngineeringDoc(
        doc_id="DOC-004",
        equipment_code="API-618-COMP",
        title="Preventive Maintenance Schedule — 4,000 Hour Overhaul",
        content=(
            "Every 4,000 operating hours on API-618 reciprocating packages: replace oil filter "
            "elements, check piston rod runout (<0.05 mm), sample crankcase oil for wear metals, "
            "and calibrate pressure safety valves (PSVs)."
        ),
        source_section="Maintenance Intervals §9.4",
    ),
]