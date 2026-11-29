"""
ENDORYS Platform — DICOM PS3.16 TID 1500 Quantitative Measurement SR Exporter
with Cryptographic CQI Provenance Digest (Task #77)

License: Apache-2.0 (Software) — Hardware & closed-loop CQI gating patent rights
reserved under Indian Patent Application No. 202641134091 (Patent Pending).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
from typing import Any


@dataclass(frozen=True)
class QUSMeasurementPacket:
    study_uid: str
    series_uid: str
    sos_m_s: float
    attenuation_db_cm_mhz: float
    cqi_score: float
    curvature_radius_mm: float
    center_frequency_mhz: float = 1.70
    operator_id: str = "ENDORYS-OPERATOR"
    cqi_threshold: float = 0.65
    timestamp_utc: str = field(
        default_factory=lambda: datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    )



    @property
    def is_cqi_accepted(self) -> bool:
        return self.cqi_score >= self.cqi_threshold


def compute_cqi_provenance_sha256(packet: QUSMeasurementPacket) -> str:
    """Computes a canonical SHA-256 provenance digest over CQI and QUS parameters."""
    canonical = json.dumps(
        {
            "study_uid": packet.study_uid,
            "series_uid": packet.series_uid,
            "sos_m_s": round(packet.sos_m_s, 4),
            "attenuation_db_cm_mhz": round(packet.attenuation_db_cm_mhz, 4),
            "cqi_score": round(packet.cqi_score, 4),
            "curvature_radius_mm": round(packet.curvature_radius_mm, 2),
            "center_frequency_mhz": round(packet.center_frequency_mhz, 3),
            "operator_id": packet.operator_id,
            "timestamp_utc": packet.timestamp_utc,
        },
        sort_keys=True,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build_dicom_tid1500_json(
    packet: QUSMeasurementPacket,
    enforce_cqi_gate: bool = True,
) -> dict[str, Any]:
    """Builds a DICOM PS3.16 TID 1500 SR JSON object with SHA-256 CQI provenance."""
    if enforce_cqi_gate and packet.cqi_score < packet.cqi_threshold:
        raise ValueError(
            f"DICOM SR Export Blocked: CQI={packet.cqi_score:.2f} < "
            f"threshold {packet.cqi_threshold:.2f}."
        )

    provenance_sha256 = compute_cqi_provenance_sha256(packet)

    return {
        "SOPClassUID": "1.2.840.10008.5.1.4.1.1.88.33",
        "Modality": "SR",
        "StudyInstanceUID": packet.study_uid,
        "SeriesInstanceUID": packet.series_uid,
        "ContentDate": packet.timestamp_utc[:8],
        "ContentTime": packet.timestamp_utc[8:],
        "CompletionFlag": "COMPLETE",
        "VerificationFlag": "VERIFIED" if packet.cqi_score >= packet.cqi_threshold else "UNVERIFIED",
        "ConceptNameCodeSequence": [
            {
                "CodeValue": "126000",
                "CodingSchemeDesignator": "DCM",
                "CodeMeaning": "Imaging Measurement Report",
            }
        ],
        "ContentSequence": [
            {
                "RelationshipType": "CONTAINS",
                "ValueType": "NUM",
                "ConceptNameCodeSequence": [
                    {
                        "CodeValue": "E001-SOS",
                        "CodingSchemeDesignator": "99ENDORYS",
                        "CodeMeaning": "Speed of Sound",
                    }
                ],
                "MeasuredValueSequence": [
                    {
                        "NumericValue": f"{packet.sos_m_s:.2f}",
                        "MeasurementUnitsCodeSequence": [
                            {"CodeValue": "m/s", "CodingSchemeDesignator": "UCUM"}
                        ],
                    }
                ],
            },
            {
                "RelationshipType": "CONTAINS",
                "ValueType": "NUM",
                "ConceptNameCodeSequence": [
                    {
                        "CodeValue": "E001-ATT",
                        "CodingSchemeDesignator": "99ENDORYS",
                        "CodeMeaning": "Acoustic Attenuation Coefficient",
                    }
                ],
                "MeasuredValueSequence": [
                    {
                        "NumericValue": f"{packet.attenuation_db_cm_mhz:.3f}",
                        "MeasurementUnitsCodeSequence": [
                            {"CodeValue": "dB/(cm.MHz)", "CodingSchemeDesignator": "UCUM"}
                        ],
                    }
                ],
            },
            {
                "RelationshipType": "CONTAINS",
                "ValueType": "NUM",
                "ConceptNameCodeSequence": [
                    {
                        "CodeValue": "E001-CQI",
                        "CodingSchemeDesignator": "99ENDORYS",
                        "CodeMeaning": "Coupling Quality Index",
                    }
                ],
                "MeasuredValueSequence": [
                    {
                        "NumericValue": f"{packet.cqi_score:.3f}",
                        "MeasurementUnitsCodeSequence": [
                            {"CodeValue": "1", "CodingSchemeDesignator": "UCUM"}
                        ],
                    }
                ],
            },
            {
                "RelationshipType": "CONTAINS",
                "ValueType": "TEXT",
                "ConceptNameCodeSequence": [
                    {
                        "CodeValue": "E001-SHA256",
                        "CodingSchemeDesignator": "99ENDORYS",
                        "CodeMeaning": "CQI Provenance SHA-256 Digest",
                    }
                ],
                "TextValue": provenance_sha256,
            },
        ],
    }
