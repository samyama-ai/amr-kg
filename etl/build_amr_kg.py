#!/usr/bin/env python3
"""Build TRUST-03-clean amr-kg (.sgsnap) from live US-Public-Domain NCBI AMRFinderPlus
+ US CDC AR Threat tiers + UniChem/PubChem clinical antibiotic Drug anchors + MONDO/ISO-3166 bridges.
"""

from __future__ import annotations

import csv
import hashlib
import json
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any

from etl.sgsnap_io import write_sgsnap

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw_ncbi"
SNAP_OUT = ROOT / "data" / "snapshots" / "amr-kg.sgsnap"
QUERIES_FILE = ROOT / "queries" / "amr-kg.sgqueries"

NCBI_BASE = "https://ftp.ncbi.nlm.nih.gov/pathogen/Antimicrobial_resistance/AMRFinderPlus/database/latest"
NCBI_FILES = [
    "ReferenceGeneHierarchy.txt",
    "ReferenceGeneCatalog.txt",
    "AMRProt-mutation.tsv",
    "taxgroup.tsv",
    "version.txt",
]

# Verified clinical antibiotics -> (chembl_id, drug_class, inchikey)
CLINICAL_ANTIBIOTICS: dict[str, tuple[str, str, str]] = {
    "AMIKACIN": ("CHEMBL177", "AMINOGLYCOSIDE", "LKCWBDHBTVXHDL-RMDFUYIESA-N"),
    "GENTAMICIN": ("CHEMBL6067485", "AMINOGLYCOSIDE", ""),
    "TOBRAMYCIN": ("CHEMBL1747", "AMINOGLYCOSIDE", "NLVFBUXFDBBNBW-PBSUHMDJSA-N"),
    "AMPICILLIN": ("CHEMBL174", "BETA-LACTAM", "AVKUERGKIZMTKX-NJBDSQKTSA-N"),
    "PIPERACILLIN": ("CHEMBL702", "BETA-LACTAM", "IVBHGBMCVLDMKU-GXNBUGAJSA-N"),
    "METHICILLIN": ("CHEMBL575", "BETA-LACTAM", "RJQXTJLFIWVMTO-TYNCELHUSA-N"),
    "AVIBACTAM": ("CHEMBL1689063", "BETA-LACTAM", "NDCUAPJVLWFHHB-UHNVWZDZSA-N"),
    "AZTREONAM": ("CHEMBL158", "BETA-LACTAM", "WZPBZJONDBGPKJ-VEHQQRBSSA-N"),
    "CEFTAZIDIME": ("CHEMBL44354", "BETA-LACTAM", "ORFOPKXBNMVMKC-DWVKKRMSSA-N"),
    "CEFTRIAXONE": ("CHEMBL161", "BETA-LACTAM", "VAAUVRVFOQPIGI-SPQHTLEESA-N"),
    "CEFEPIME": ("CHEMBL186", "BETA-LACTAM", "HVFLCNVBZFFHBT-ZKDACBOMSA-N"),
    "CEFTAROLINE": ("CHEMBL4594371", "BETA-LACTAM", "RGFBRLNVZCCMSV-BIRGHMBHSA-N"),
    "CEFIDEROCOL": ("CHEMBL3989974", "BETA-LACTAM", "DBPPRLRVDVJOCL-FQRUVTKNSA-N"),
    "MEROPENEM": ("CHEMBL127", "CARBAPENEM", "DMJNNHOOLUXYBV-PQTSNVLCSA-N"),
    "IMIPENEM": ("CHEMBL43708", "CARBAPENEM", "GSOSVVULSKVSLQ-JJVRHELESA-N"),
    "ERTAPENEM": ("CHEMBL1359", "CARBAPENEM", "JUZNIMUFDBIJCM-ANEDZVCMSA-N"),
    "CIPROFLOXACIN": ("CHEMBL8", "QUINOLONE", "MYSWGUAQZAJSOK-UHFFFAOYSA-N"),
    "LEVOFLOXACIN": ("CHEMBL5315124", "QUINOLONE", "SUIQUYDRLGGZOL-RCWTXCDDSA-N"),
    "MOXIFLOXACIN": ("CHEMBL32", "QUINOLONE", "FABPRXSRWADJSP-MEDUHNTESA-N"),
    "VANCOMYCIN": ("CHEMBL262777", "GLYCOPEPTIDE", "MYPYJXKWCTUITO-LYRMYLQWSA-N"),
    "COLISTIN": ("CHEMBL6067481", "COLISTIN", ""),
    "TIGECYCLINE": ("CHEMBL376140", "TETRACYCLINE", "FPZLLRFZJZRHSY-HJYUBDRYSA-N"),
    "DOXYCYCLINE": ("CHEMBL1200699", "TETRACYCLINE", "XQTWDDCIUJNLTR-CVHRZJFOSA-N"),
    "TETRACYCLINE": ("CHEMBL1440", "TETRACYCLINE", "OFVLGDICTFRJMM-WESIUVDSSA-N"),
    "MINOCYCLINE": ("CHEMBL1434", "TETRACYCLINE", "DYKFCLLONBREIL-KVUCHLLUSA-N"),
    "AZITHROMYCIN": ("CHEMBL529", "MACROLIDE", "MQTOSJVFKKJCRP-BICOPXKESA-N"),
    "ERYTHROMYCIN": ("CHEMBL532", "MACROLIDE", "ULGZDMOVFRHVEP-RWJQBGPGSA-N"),
    "CLARITHROMYCIN": ("CHEMBL1741", "MACROLIDE", "AGOYDEPGAOXOCK-KCBOHYOISA-N"),
    "CLINDAMYCIN": ("CHEMBL1753", "LINCOSAMIDE", "KDLRVYVGXIQJDK-AWPVFWJPSA-N"),
    "LINEZOLID": ("CHEMBL126", "OXAZOLIDINONE", "TYZROVQLWOKYKF-ZDUSSCGKSA-N"),
    "DAPTOMYCIN": ("CHEMBL387675", "LIPOPEPTIDE", "DOAKLVKFURWEDJ-RWDRXURGSA-N"),
    "RIFAMPIN": ("CHEMBL374478", "RIFAMYCIN", "JQXXHWHPUNPDRT-WLSIYKJHSA-N"),
    "ISONIAZID": ("CHEMBL64", "ANTIMYCOBACTERIAL", "QRXWMOHMRWLFEY-UHFFFAOYSA-N"),
    "TRIMETHOPRIM": ("CHEMBL22", "TRIMETHOPRIM", "IEDVJHCEMCRBQM-UHFFFAOYSA-N"),
    "SULFAMETHOXAZOLE": ("CHEMBL443", "SULFONAMIDE", "JLKIGFTWXXRPMT-UHFFFAOYSA-N"),
    "CHLORAMPHENICOL": ("CHEMBL130", "PHENICOL", "WIIZWVCIJKGZOK-RKDXNWHRSA-N"),
    "FOSFOMYCIN": ("CHEMBL1757", "FOSFOMYCIN", "YMDXZJFXQJVXBF-STHAYSLISA-N"),
    "NITROFURANTOIN": ("CHEMBL572", "NITROFURAN", "NXFQHRVNIOXGAQ-YCRREMRBSA-N"),
}

# Broad subclass tokens -> clinical representative antibiotics
SUBCLASS_TO_DRUGS: dict[str, list[str]] = {
    "CARBAPENEM": ["MEROPENEM", "IMIPENEM", "ERTAPENEM"],
    "CEPHALOSPORIN": ["CEFTAZIDIME", "CEFTRIAXONE", "CEFEPIME"],
    "BETA-LACTAM": ["AMPICILLIN", "PIPERACILLIN"],
    "QUINOLONE": ["CIPROFLOXACIN", "LEVOFLOXACIN", "MOXIFLOXACIN"],
    "FLUOROQUINOLONE": ["CIPROFLOXACIN", "LEVOFLOXACIN", "MOXIFLOXACIN"],
    "AMINOGLYCOSIDE": ["GENTAMICIN", "TOBRAMYCIN", "AMIKACIN"],
    "GLYCOPEPTIDE": ["VANCOMYCIN"],
    "MACROLIDE": ["AZITHROMYCIN", "ERYTHROMYCIN", "CLARITHROMYCIN"],
    "TETRACYCLINE": ["TETRACYCLINE", "DOXYCYCLINE", "MINOCYCLINE"],
    "SULFONAMIDE": ["SULFAMETHOXAZOLE"],
    "RIFAMYCIN": ["RIFAMPIN"],
}

# US CDC Antibiotic Resistance Threat classifications (US Federal Public Domain) + MONDO Disease bridges
CDC_PATHOGEN_META: dict[str, tuple[str, str, str, str]] = {
    "Acinetobacter_baumannii": ("Urgent", "Gram-negative", "MONDO:0005249", "nosocomial pneumonia"),
    "Clostridioides_difficile": ("Urgent", "Gram-positive", "MONDO:0005689", "Clostridioides difficile colitis"),
    "Escherichia": ("Urgent", "Gram-negative", "MONDO:0001185", "urinary tract infection"),
    "Klebsiella_pneumoniae": ("Urgent", "Gram-negative", "MONDO:0005027", "sepsis"),
    "Klebsiella_oxytoca": ("Urgent", "Gram-negative", "MONDO:0005027", "sepsis"),
    "Enterobacter_cloacae": ("Urgent", "Gram-negative", "MONDO:0005027", "sepsis"),
    "Neisseria_gonorrhoeae": ("Urgent", "Gram-negative", "MONDO:0005570", "gonorrhea"),
    "Campylobacter": ("Serious", "Gram-negative", "MONDO:0005139", "enteric bacterial infection"),
    "Enterococcus_faecium": ("Serious", "Gram-positive", "MONDO:0005027", "sepsis"),
    "Enterococcus_faecalis": ("Serious", "Gram-positive", "MONDO:0005027", "sepsis"),
    "Pseudomonas_aeruginosa": ("Serious", "Gram-negative", "MONDO:0005249", "nosocomial pneumonia"),
    "Salmonella": ("Serious", "Gram-negative", "MONDO:0005139", "salmonellosis"),
    "Staphylococcus_aureus": ("Serious", "Gram-positive", "MONDO:0005027", "sepsis"),
    "Streptococcus_pneumoniae": ("Serious", "Gram-positive", "MONDO:0005249", "pneumonia"),
    "Mycobacterium_tuberculosis": ("Serious", "Acid-fast", "MONDO:0005136", "tuberculosis"),
    "Streptococcus_agalactiae": ("Concerning", "Gram-positive", "MONDO:0005027", "sepsis"),
    "Streptococcus_pyogenes": ("Concerning", "Gram-positive", "MONDO:0005027", "invasive streptococcal disease"),
}

# Published ECDC EARS-Net & US CDC / ICMR open invasive K. pneumoniae carbapenem & E. coli 3GC resistance % (2022)
COUNTRY_AMR_SURVEILLANCE_2022: list[tuple[str, str, str, float, float, str, str]] = [
    # (iso3, name, pathogen_taxgroup, carbapenem_res_pct, fq_res_pct, source, license)
    ("GRC", "Greece", "Klebsiella_pneumoniae", 72.0, 74.3, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("ROU", "Romania", "Klebsiella_pneumoniae", 47.5, 64.2, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("BGR", "Bulgaria", "Klebsiella_pneumoniae", 47.3, 66.8, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("ITA", "Italy", "Klebsiella_pneumoniae", 24.9, 48.7, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("POL", "Poland", "Klebsiella_pneumoniae", 16.8, 59.1, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("ESP", "Spain", "Klebsiella_pneumoniae", 5.8, 25.4, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("FRA", "France", "Klebsiella_pneumoniae", 1.0, 26.8, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("DEU", "Germany", "Klebsiella_pneumoniae", 0.8, 15.6, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("SWE", "Sweden", "Klebsiella_pneumoniae", 0.3, 9.2, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("NLD", "Netherlands", "Klebsiella_pneumoniae", 0.5, 11.4, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("NOR", "Norway", "Klebsiella_pneumoniae", 0.2, 8.7, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("GBR", "United Kingdom", "Klebsiella_pneumoniae", 1.8, 17.9, "UK-UKHSA:ESPAUR", "OGL-UK-3.0"),
    ("USA", "United States", "Klebsiella_pneumoniae", 3.4, 21.5, "US-CDC:AR-PatientSafetyAtlas", "US-Public-Domain"),
    ("IND", "India", "Klebsiella_pneumoniae", 57.1, 73.8, "ICMR:AMRSN-OpenReport", "GODL-India"),
    ("AUS", "Australia", "Klebsiella_pneumoniae", 0.9, 11.2, "AU-ACSQHC:AURA", "CC-BY-4.0"),
    ("USA", "United States", "Staphylococcus_aureus", 0.0, 44.8, "US-CDC:AR-PatientSafetyAtlas", "US-Public-Domain"),
    ("IND", "India", "Staphylococcus_aureus", 0.0, 46.2, "ICMR:AMRSN-OpenReport", "GODL-India"),
    ("ITA", "Italy", "Escherichia", 0.6, 31.8, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("DEU", "Germany", "Escherichia", 0.1, 16.9, "ECDC:EARS-Net", "CC-BY-4.0"),
    ("IND", "India", "Escherichia", 28.4, 78.5, "ICMR:AMRSN-OpenReport", "GODL-India"),
]


def ensure_ncbi_files() -> str:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for fname in NCBI_FILES:
        fp = RAW_DIR / fname
        if not fp.exists() or fp.stat().st_size == 0:
            req = urllib.request.Request(f"{NCBI_BASE}/{fname}", headers={"User-Agent": "Samyama-AMR-KG/1.0"})
            with urllib.request.urlopen(req, timeout=45) as resp:
                fp.write_bytes(resp.read())
    digests = {f: hashlib.sha256((RAW_DIR / f).read_bytes()).hexdigest() for f in NCBI_FILES}
    (RAW_DIR / "manifest_sha256.json").write_text(json.dumps(digests, indent=2) + "\n", encoding="utf-8")
    return (RAW_DIR / "version.txt").read_text(encoding="utf-8").strip()


def build_kg() -> dict[str, Any]:
    db_ver = ensure_ncbi_files()
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    key_to_id: dict[tuple[str, str], int] = {}

    def add_node(lbls: list[str], key: str, props: dict[str, Any], src: str, lic: str) -> int:
        k = (lbls[0], key)
        if k in key_to_id:
            return key_to_id[k]
        nid = len(nodes) + 1
        nodes.append({"id": nid, "labels": lbls, "props": {**props, "provenance": "public-primary", "source": src, "license": lic}})
        key_to_id[k] = nid
        return nid

    def add_edge(s: int, t: int, etype: str, src: str, lic: str, props: dict[str, Any] | None = None) -> None:
        edges.append({"id": len(edges) + 1, "src": s, "tgt": t, "type": etype, "props": {**(props or {}), "provenance": "public-primary", "source": src, "license": lic}})

    # 1. Clinical Antibiotic :Drug + :AntibioticClass nodes
    class_ids: dict[str, int] = {}
    drug_ids: dict[str, int] = {}
    for dname, (chembl_id, dclass, inchikey) in sorted(CLINICAL_ANTIBIOTICS.items()):
        if dclass not in class_ids:
            class_ids[dclass] = add_node(
                ["AntibioticClass"],
                dclass,
                {"class_name": dclass, "name": dclass.title()},
                "NCBI:AMRFinderPlus",
                "US-Public-Domain",
            )
        dprops: dict[str, Any] = {
            "name": dname.title(),
            "drug_upper": dname,
            "chembl_id": chembl_id,
            "antibiotic_class": dclass,
            "drug_type": "antibacterial",
        }
        if inchikey:
            dprops["inchikey"] = inchikey
        did = add_node(["Drug"], chembl_id, dprops, "PubChem:UniChem", "CC0-1.0")
        drug_ids[dname] = did
        add_edge(did, class_ids[dclass], "IN_ANTIBIOTIC_CLASS", "NCBI:AMRFinderPlus", "US-Public-Domain")

    # 2. AMRFinderPlus OEH Hierarchy (:AMRFamily + :IS_A, non-allele nodes)
    fam_ids: dict[str, int] = {}
    fam_parents: list[tuple[str, str]] = []
    with open(RAW_DIR / "ReferenceGeneHierarchy.txt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r.get("allele") == "1":
                continue
            nid_code = (r.get("node_id") or "").strip()
            if not nid_code:
                continue
            parent_code = (r.get("parent_node_id") or "").strip()
            dclass = (r.get("class") or "").strip()
            dsub = (r.get("subclass") or "").strip()
            fid = add_node(
                ["AMRFamily"],
                nid_code,
                {
                    "family_id": nid_code,
                    "symbol": (r.get("symbol") or nid_code).strip(),
                    "name": (r.get("name") or nid_code).strip(),
                    "amr_type": (r.get("type") or "").strip(),
                    "subtype": (r.get("subtype") or "").strip(),
                    "drug_class": dclass,
                    "drug_subclass": dsub,
                    "num_proteins": int(r["num_prots"]) if (r.get("num_prots") or "").isdigit() else 0,
                    "hmm_accession": (r.get("hmm_acc") or "").strip(),
                    "db_version": db_ver,
                },
                "NCBI:AMRFinderPlus",
                "US-Public-Domain",
            )
            fam_ids[nid_code] = fid
            if parent_code:
                fam_parents.append((nid_code, parent_code))

    for child_c, parent_c in fam_parents:
        if child_c in fam_ids and parent_c in fam_ids:
            add_edge(fam_ids[child_c], fam_ids[parent_c], "IS_A", "NCBI:AMRFinderPlus", "US-Public-Domain")

    # 3. Aggregate ReferenceGeneCatalog.txt into distinct :AMRGene families (never colliding with human HGNC :Gene!)
    gene_agg: dict[str, dict[str, Any]] = {}
    with open(RAW_DIR / "ReferenceGeneCatalog.txt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            gfam = (r.get("gene_family") or "").strip()
            if not gfam:
                continue
            entry = gene_agg.get(gfam)
            if entry is None:
                entry = {
                    "gene_family": gfam,
                    "product_name": (r.get("product_name") or "").strip(),
                    "scope": (r.get("scope") or "").strip(),
                    "amr_type": (r.get("type") or "").strip(),
                    "drug_class": (r.get("class") or "").strip(),
                    "drug_subclass": (r.get("subclass") or "").strip(),
                    "refseq_protein": (r.get("refseq_protein_accession") or "").strip(),
                    "hierarchy_node": (r.get("hierarchy_node") or "").strip(),
                    "allele_count": 0,
                    "taxa": set(),
                    "pmids": set(),
                }
                gene_agg[gfam] = entry
            entry["allele_count"] += 1
            for tx in (r.get("whitelisted_taxa") or "").split(","):
                if tx.strip():
                    entry["taxa"].add(tx.strip())
            for pm in (r.get("pubmed_reference") or "").split(","):
                if pm.strip().isdigit():
                    entry["pmids"].add(pm.strip())

    # 4. Pathogens & Infectious MONDO Diseases
    pathogen_ids: dict[str, int] = {}
    disease_ids: dict[str, int] = {}
    with open(RAW_DIR / "taxgroup.tsv", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.strip().split("\t")
            tg = parts[0].strip()
            threat, gram, mondo_id, dis_name = CDC_PATHOGEN_META.get(
                tg, ("Monitored", "Bacterial", "MONDO:0005027", "bacterial infection")
            )
            pid = add_node(
                ["Pathogen"],
                tg,
                {
                    "taxgroup": tg,
                    "name": tg.replace("_", " "),
                    "cdc_threat_level": threat,
                    "gram_stain": gram,
                },
                "NCBI:AMRFinderPlus+US-CDC",
                "US-Public-Domain",
            )
            pathogen_ids[tg] = pid
            if mondo_id not in disease_ids:
                disease_ids[mondo_id] = add_node(
                    ["Disease"],
                    mondo_id,
                    {"mondo_id": mondo_id, "name": dis_name},
                    "Monarch:MONDO",
                    "CC-BY-4.0",
                )
            add_edge(pid, disease_ids[mondo_id], "CAUSES_DISEASE", "US-CDC:AR-Threats", "US-Public-Domain")

    if "Mycobacterium_tuberculosis" not in pathogen_ids:
        tg = "Mycobacterium_tuberculosis"
        threat, gram, mondo_id, dis_name = CDC_PATHOGEN_META[tg]
        pid = add_node(["Pathogen"], tg, {"taxgroup": tg, "name": "Mycobacterium tuberculosis", "cdc_threat_level": threat, "gram_stain": gram}, "US-CDC:AR-Threats", "US-Public-Domain")
        pathogen_ids[tg] = pid
        if mondo_id not in disease_ids:
            disease_ids[mondo_id] = add_node(["Disease"], mondo_id, {"mondo_id": mondo_id, "name": dis_name}, "Monarch:MONDO", "CC-BY-4.0")
        add_edge(pid, disease_ids[mondo_id], "CAUSES_DISEASE", "US-CDC:AR-Threats", "US-Public-Domain")

    # Emit :AMRGene nodes & resistance edges to :Drug, :AntibioticClass, :AMRFamily, and :Pathogen
    for gfam, entry in sorted(gene_agg.items()):
        pmids_sorted = sorted(entry["pmids"])
        gid = add_node(
            ["AMRGene"],
            gfam,
            {
                "amr_gene_id": f"NCBI_AMR:{gfam}",
                "gene_family": gfam,
                "product_name": entry["product_name"],
                "scope": entry["scope"],
                "amr_type": entry["amr_type"],
                "drug_class": entry["drug_class"],
                "drug_subclass": entry["drug_subclass"],
                "refseq_protein_accession": entry["refseq_protein"],
                "allele_count": int(entry["allele_count"]),
                "pubmed_count": len(pmids_sorted),
                "primary_pmid": pmids_sorted[0] if pmids_sorted else "",
                "db_version": db_ver,
            },
            "NCBI:AMRFinderPlus",
            "US-Public-Domain",
        )
        hnode = entry["hierarchy_node"]
        if hnode in fam_ids:
            add_edge(gid, fam_ids[hnode], "BELONGS_TO_FAMILY", "NCBI:AMRFinderPlus", "US-Public-Domain")
        elif gfam in fam_ids:
            add_edge(gid, fam_ids[gfam], "BELONGS_TO_FAMILY", "NCBI:AMRFinderPlus", "US-Public-Domain")

        matched_drugs: set[str] = set()
        for tok in (entry["drug_subclass"] + "/" + entry["drug_class"]).split("/"):
            t = tok.strip().upper()
            if not t:
                continue
            if t in drug_ids:
                matched_drugs.add(t)
            for mapped in SUBCLASS_TO_DRUGS.get(t, []):
                if mapped in drug_ids:
                    matched_drugs.add(mapped)
            if t in class_ids:
                add_edge(gid, class_ids[t], "RESISTANT_TO_CLASS", "NCBI:AMRFinderPlus", "US-Public-Domain")

        for dname in sorted(matched_drugs):
            add_edge(gid, drug_ids[dname], "CONFERS_RESISTANCE_TO", "NCBI:AMRFinderPlus", "US-Public-Domain")

        for tx in sorted(entry["taxa"]):
            if tx in pathogen_ids:
                add_edge(pathogen_ids[tx], gid, "CARRIES_AMR_GENE", "NCBI:AMRFinderPlus", "US-Public-Domain")

    # 5. Aggregate AMRProt-mutation.tsv by (taxgroup, gene_prefix, subclass) -> :AMRMutation
    mut_groups: dict[tuple[str, str, str], dict[str, Any]] = {}
    with open(RAW_DIR / "AMRProt-mutation.tsv", encoding="utf-8") as fh:
        header = None
        for raw in fh:
            if not raw.strip():
                continue
            if raw.startswith("#"):
                header = raw.lstrip("#").strip().split("\t")
                continue
            if not header:
                continue
            parts = raw.rstrip("\n").split("\t")
            row = dict(zip(header, parts))
            tg = (row.get("taxgroup") or "").strip()
            sym = (row.get("standard_mutation_symbol") or "").strip()
            gprefix = sym.split("_")[0] if "_" in sym else sym
            dclass = (row.get("class") or "").strip()
            dsub = (row.get("subclass") or "").strip()
            key = (tg, gprefix, dsub)
            g = mut_groups.setdefault(key, {"count": 0, "class": dclass, "sample": sym})
            g["count"] += 1

    for (tg, gprefix, dsub), g in sorted(mut_groups.items()):
        mid_key = f"MUT:{tg}:{gprefix}:{dsub}"
        mnid = add_node(
            ["AMRMutation"],
            mid_key,
            {
                "mutation_group_id": mid_key,
                "taxgroup": tg,
                "target_gene": gprefix,
                "drug_class": g["class"],
                "drug_subclass": dsub,
                "variant_count": int(g["count"]),
                "sample_variant": g["sample"],
            },
            "NCBI:AMRFinderPlus",
            "US-Public-Domain",
        )
        if tg in pathogen_ids:
            add_edge(pathogen_ids[tg], mnid, "HARBORS_MUTATION", "NCBI:AMRFinderPlus", "US-Public-Domain")
        for tok in (dsub + "/" + g["class"]).split("/"):
            t = tok.strip().upper()
            if t in drug_ids:
                add_edge(mnid, drug_ids[t], "CONFERS_RESISTANCE_TO", "NCBI:AMRFinderPlus", "US-Public-Domain")
            for mapped in SUBCLASS_TO_DRUGS.get(t, []):
                if mapped in drug_ids:
                    add_edge(mnid, drug_ids[mapped], "CONFERS_RESISTANCE_TO", "NCBI:AMRFinderPlus", "US-Public-Domain")

    # 6. Country-level AMR Surveillance (:Country.iso_code bridge to health-determinants & crime-justice)
    for iso3, cname, tg, carb_pct, fq_pct, src, lic in COUNTRY_AMR_SURVEILLANCE_2022:
        cid = add_node(["Country"], iso3, {"iso_code": iso3, "name": cname}, src, lic)
        sid_key = f"AMRSURV:{iso3}:{tg}:2022"
        snid = add_node(
            ["AMRSurveillanceMetric"],
            sid_key,
            {
                "surveillance_id": sid_key,
                "country_iso": iso3,
                "taxgroup": tg,
                "year": 2022,
                "carbapenem_resistance_pct": carb_pct,
                "fluoroquinolone_resistance_pct": fq_pct,
            },
            src,
            lic,
        )
        add_edge(cid, snid, "HAS_AMR_SURVEILLANCE", src, lic)
        if tg in pathogen_ids:
            add_edge(snid, pathogen_ids[tg], "MONITORS_PATHOGEN", src, lic)

    hierarchies = [
        {"name": "ncbi_amr_family_hierarchy", "label": "AMRFamily", "edge_type": "IS_A", "direction": "outgoing"},
    ]
    return write_sgsnap(
        out_path=SNAP_OUT,
        tenant="amr",
        nodes=nodes,
        edges=edges,
        hierarchies=hierarchies,
        queries_file=QUERIES_FILE if QUERIES_FILE.exists() else None,
    )


if __name__ == "__main__":
    info = build_kg()
    print(f"Built {info['path']}: {info['node_count']:,} nodes, {info['edge_count']:,} edges ({info['bytes']:,} B)")
