"""
ENDORYS Platform â€” Quantitative Ultrasound Pathology & Biomarker Reference Matrix

Maps major human pathology domains (metabolic/hepatic steatosis & fibrosis,
oncology/glandular lesions, vascular atherosclerosis, musculoskeletal tendinopathy
& sarcopenia, pulmonary/pleural fluid, dermal/diabetic foot edema, urological,
and neonatal/neuro-ophthalmic conditions) to their underlying anatomical curvature
profiles, acoustic tissue physics shifts (SoS & attenuation), and CQI gates.

Disclaimer: Pre-prototype research reference taxonomy only. Not a clinical
diagnostic decision tool.

License: Apache-2.0 (Software) â€” Hardware & closed-loop CQI gating patent rights
reserved under Indian Patent Application No. 202641134091 (Patent Pending).
"""

from __future__ import annotations

from dataclasses import dataclass

from research.anatomical_profiles import (
    ANATOMICAL_PROFILES,
    AnatomicalTargetProfile,
)


@dataclass(frozen=True)
class PathologyBiomarkerEntry:
    condition_code: str
    clinical_domain: str
    conditions_covered: str
    anatomical_profile_key: str
    acoustic_physics_mechanism: str
    expected_biomarker_shift: str

    @property
    def anatomical_profile(self) -> AnatomicalTargetProfile:
        return ANATOMICAL_PROFILES[self.anatomical_profile_key]


PATHOLOGY_BIOMARKER_MATRIX: dict[str, PathologyBiomarkerEntry] = {
    "MASLD_HEPATIC_FIBROSIS": PathologyBiomarkerEntry(
        condition_code="MASLD_HEPATIC_FIBROSIS",
        clinical_domain="Hepatobiliary & Metabolic",
        conditions_covered="MASLD/MASH (fatty liver), hepatic fibrosis, cirrhosis, CKD cortical fibrosis",
        anatomical_profile_key="HEPATIC_INTERCOSTAL",
        acoustic_physics_mechanism="Intracellular lipid droplets reduce SoS and raise attenuation; collagen cross-linking elevates stiffness/SoS.",
        expected_biomarker_shift="Steatosis: SoS drops toward 1480-1520 m/s, attenuation rises > 0.65 dB/cm/MHz.",
    ),
    "BREAST_THYROID_ONCOLOGY": PathologyBiomarkerEntry(
        condition_code="BREAST_THYROID_ONCOLOGY",
        clinical_domain="Oncology & Glandular",
        conditions_covered="Breast carcinoma, dense breast parenchyma, thyroid nodules, Hashimoto's, lymphadenopathy",
        anatomical_profile_key="BREAST_THYROID",
        acoustic_physics_mechanism="Desmoplastic cellular density elevates focal SoS while compliant coupling prevents compression bias.",
        expected_biomarker_shift="Focal lesion SoS elevation (+20 to +60 m/s vs surrounding adipose/glandular tissue).",
    ),
    "CAROTID_PAD_VASCULAR": PathologyBiomarkerEntry(
        condition_code="CAROTID_PAD_VASCULAR",
        clinical_domain="Cardiovascular & Peripheral Vascular",
        conditions_covered="Carotid atherosclerosis, vulnerable lipid plaque, PAD, DVT, AV fistula stenosis, heart failure JVP/IVC",
        anatomical_profile_key="PERIPHERAL_VASCULAR",
        acoustic_physics_mechanism="Lipid-rich plaque cores lower local SoS vs fibrotic/calcified wall remodeling; cylindrical cradle prevents collapse.",
        expected_biomarker_shift="Wall impedance contrast and pulse-wave transit stability across R=25-55 mm limbs/neck.",
    ),
    "MSK_TENDINOPATHY_SARCOPENIA": PathologyBiomarkerEntry(
        condition_code="MSK_TENDINOPATHY_SARCOPENIA",
        clinical_domain="Musculoskeletal & Neuromuscular",
        conditions_covered="Achilles/patellar/rotator-cuff tendinopathy, sarcopenia, muscular dystrophy, rheumatoid synovitis, osteoporosis",
        anatomical_profile_key="MSK_TENDON",
        acoustic_physics_mechanism="Collagen fibril disorganization and myosteatosis disrupt anisotropic SoS and increase backscatter attenuation.",
        expected_biomarker_shift="Tendinopathy/Sarcopenia: SoS drops 30-90 m/s below healthy aligned tendon/muscle baseline.",
    ),
    "PULMONARY_EDEMA_ARDS": PathologyBiomarkerEntry(
        condition_code="PULMONARY_EDEMA_ARDS",
        clinical_domain="Pulmonary & Critical Care",
        conditions_covered="Cardiogenic pulmonary edema, ARDS, pneumonia, pleural effusion, pneumothorax triage",
        anatomical_profile_key="THORACIC_PLEURAL",
        acoustic_physics_mechanism="Subpleural interstitial fluid alters pleural reflection ratios; CQI firewall blocks rib-gap false artifacts.",
        expected_biomarker_shift="CQI >= 0.75 verified pleural reflection and subpleural attenuation slope.",
    ),
    "DIABETIC_FOOT_LYMPHEDEMA": PathologyBiomarkerEntry(
        condition_code="DIABETIC_FOOT_LYMPHEDEMA",
        clinical_domain="Dermatology, Wound Care & Metabolic Foot",
        conditions_covered="Diabetic foot ulceration (DFU), deep-tissue pressure injury, lymphedema, scleroderma, burn depth",
        anatomical_profile_key="PLANTAR_WOUND",
        acoustic_physics_mechanism="Subdermal interstitial edema lowers tissue SoS while dermal fibrosis (scleroderma) raises attenuation.",
        expected_biomarker_shift="Early subdermal edema SoS drop (-15 to -40 m/s) prior to epidermal breakdown.",
    ),
    "UROLOGICAL_OBSTETRIC_TELEMETRY": PathologyBiomarkerEntry(
        condition_code="UROLOGICAL_OBSTETRIC_TELEMETRY",
        clinical_domain="Urological, Pelvic & Obstetric",
        conditions_covered="Neurogenic bladder, post-op urinary retention, cervical remodeling, longitudinal fetal/uterine telemetry",
        anatomical_profile_key="UROLOGICAL_OBSTETRIC",
        acoustic_physics_mechanism="Low-duty-cycle wearable coupling tracks fluid boundary transit and cervical attenuation over time.",
        expected_biomarker_shift="Continuous volume and wall-attenuation trajectory with motion-artifact CQI rejection.",
    ),
    "NEONATAL_HIE_ONSD": PathologyBiomarkerEntry(
        condition_code="NEONATAL_HIE_ONSD",
        clinical_domain="Pediatric, Neonatal & Neuro-Ophthalmic",
        conditions_covered="Neonatal HIE, hydrocephalus, IVH, pediatric hip dysplasia (DDH), elevated ICP via optic nerve sheath (ONSD)",
        anatomical_profile_key="PEDIATRIC_NEONATAL",
        acoustic_physics_mechanism="Ultra-low-pressure conformal interface conforms to R=12-45 mm fontanelle/eyelid without compression.",
        expected_biomarker_shift="Coupling-gated CQI >= 0.82 cranial/ocular acoustic window stability.",
    ),
}


def list_conditions_by_curvatures(max_radius_mm: float) -> list[PathologyBiomarkerEntry]:
    """Returns all pathology domains whose anatomical curvature fits within max_radius_mm."""
    return [
        entry
        for entry in PATHOLOGY_BIOMARKER_MATRIX.values()
        if entry.anatomical_profile.curvature_radius_range_mm[0] <= max_radius_mm
    ]
