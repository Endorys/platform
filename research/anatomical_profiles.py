"""
ENDORYS Platform — Whole-Body Anatomical Curvature Profiles & @require_cqi AI Firewall

Maps curved human anatomical targets (hepatobiliary, breast/thyroid, peripheral
vascular, musculoskeletal tendons, thoracic/pleural, urological/obstetric,
pediatric/neonatal, and plantar tissue) to geometric curvature bounds, expected
Speed-of-Sound (SoS) envelopes, and deterministic CQI gating thresholds. Also
provides the @require_cqi pre-inference quality firewall for diagnostic AI models.

License: Apache-2.0 (Software) — Hardware & closed-loop CQI gating patent rights
reserved under Indian Patent Application No. 202641134091 (Patent Pending).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import wraps
from typing import Any, Callable, TypeVar

from research.dicom_sr_exporter import QUSMeasurementPacket

F = TypeVar("F", bound=Callable[..., Any])


@dataclass(frozen=True)
class AnatomicalTargetProfile:
    target_code: str
    anatomical_system: str
    representative_structures: str
    curvature_radius_range_mm: tuple[float, float]
    expected_sos_range_m_s: tuple[float, float]
    recommended_cqi_threshold: float
    coupling_interface_note: str


ANATOMICAL_PROFILES: dict[str, AnatomicalTargetProfile] = {
    "HEPATIC_INTERCOSTAL": AnatomicalTargetProfile(
        target_code="HEPATIC_INTERCOSTAL",
        anatomical_system="Hepatobiliary & Abdomen",
        representative_structures="Liver parenchyma, intercostal rib spaces, spleen, renal cortex",
        curvature_radius_range_mm=(80.0, 150.0),
        expected_sos_range_m_s=(1480.0, 1590.0),
        recommended_cqi_threshold=0.75,
        coupling_interface_note="Segmented conformal array bridging rib spaces with ~1.50 MRayl pad.",
    ),
    "BREAST_THYROID": AnatomicalTargetProfile(
        target_code="BREAST_THYROID",
        anatomical_system="Breast & Superficial Glands",
        representative_structures="Breast parenchyma, thyroid lobes, parotid/submandibular glands",
        curvature_radius_range_mm=(35.0, 85.0),
        expected_sos_range_m_s=(1430.0, 1560.0),
        recommended_cqi_threshold=0.80,
        coupling_interface_note="Low-durometer ~1.50 MRayl compliant ribbon preventing compression drift.",
    ),
    "PERIPHERAL_VASCULAR": AnatomicalTargetProfile(
        target_code="PERIPHERAL_VASCULAR",
        anatomical_system="Peripheral & Cervical Vasculature",
        representative_structures="Carotid bifurcation, radial/brachial arteries, femoral vessels, AV fistulas",
        curvature_radius_range_mm=(25.0, 55.0),
        expected_sos_range_m_s=(1530.0, 1610.0),
        recommended_cqi_threshold=0.80,
        coupling_interface_note="Cylindrical conformal cradle (R=25-55 mm) with dry-elastomer telemetry option.",
    ),
    "MSK_TENDON": AnatomicalTargetProfile(
        target_code="MSK_TENDON",
        anatomical_system="Musculoskeletal (MSK) & Tendons",
        representative_structures="Achilles tendon, patellar tendon, rotator cuff, plantar fascia",
        curvature_radius_range_mm=(20.0, 65.0),
        expected_sos_range_m_s=(1580.0, 1750.0),
        recommended_cqi_threshold=0.82,
        coupling_interface_note="High-curvature saddle (R=20-45 mm) eliminating malleolar/shoulder air voids.",
    ),
    "THORACIC_PLEURAL": AnatomicalTargetProfile(
        target_code="THORACIC_PLEURAL",
        anatomical_system="Thoracic & Pulmonary Pleura",
        representative_structures="Anterior/lateral chest wall, pleural line, costophrenic recess",
        curvature_radius_range_mm=(90.0, 160.0),
        expected_sos_range_m_s=(1450.0, 1570.0),
        recommended_cqi_threshold=0.75,
        coupling_interface_note="CQI pre-inference gate blocking false pleural/B-line artifacts from rib gaps.",
    ),
    "UROLOGICAL_OBSTETRIC": AnatomicalTargetProfile(
        target_code="UROLOGICAL_OBSTETRIC",
        anatomical_system="Pelvic, Urological & Obstetric",
        representative_structures="Urinary bladder, gravid abdominal wall, pelvic floor",
        curvature_radius_range_mm=(60.0, 140.0),
        expected_sos_range_m_s=(1480.0, 1560.0),
        recommended_cqi_threshold=0.72,
        coupling_interface_note="Wearable adhesive ~1.50 MRayl patch for longitudinal volume/wall tracking.",
    ),
    "PEDIATRIC_NEONATAL": AnatomicalTargetProfile(
        target_code="PEDIATRIC_NEONATAL",
        anatomical_system="Pediatric & Neonatal",
        representative_structures="Anterior cranial fontanelle, neonatal abdomen, pediatric hip",
        curvature_radius_range_mm=(15.0, 45.0),
        expected_sos_range_m_s=(1470.0, 1560.0),
        recommended_cqi_threshold=0.82,
        coupling_interface_note="Miniature pre-molded conformal interface eliminating excess gel mounds.",
    ),
    "PLANTAR_WOUND": AnatomicalTargetProfile(
        target_code="PLANTAR_WOUND",
        anatomical_system="Plantar Foot & Peri-Wound Tissue",
        representative_structures="Plantar metatarsal heads, calcaneal heel pad, peri-wound subdermis",
        curvature_radius_range_mm=(18.0, 40.0),
        expected_sos_range_m_s=(1460.0, 1600.0),
        recommended_cqi_threshold=0.80,
        coupling_interface_note="Single-use sterile coupling strip with force-regulated contact gating.",
    ),
}


def get_anatomical_profile(target_code: str) -> AnatomicalTargetProfile:
    """Retrieves an anatomical curvature and CQI profile by target code."""
    key = target_code.strip().upper()
    if key not in ANATOMICAL_PROFILES:
        raise KeyError(f"Unknown anatomical profile: {target_code}")
    return ANATOMICAL_PROFILES[key]


def require_cqi(min_score: float = 0.80) -> Callable[[F], F]:
    """Pre-inference AI firewall decorator blocking neural inference on low-CQI frames."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(packet: QUSMeasurementPacket, *args: Any, **kwargs: Any) -> Any:
            if packet.cqi_score < min_score:
                raise ValueError(
                    f"AI Inference Blocked by CQI Firewall: CQI={packet.cqi_score:.2f} < "
                    f"required {min_score:.2f}. Re-establish conformal coupling before inference."
                )
            return func(packet, *args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator
