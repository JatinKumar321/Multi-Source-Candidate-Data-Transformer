import argparse
import json
import os
import sys
from src.extractors import CSVExtractor, TXTExtractor, ATSJSONExtractor
from src.merger import ProfileMerger
from src.projector import Projector

def main():
    parser=argparse.ArgumentParser(description="Data Transformer")
    parser.add_argument("--inputs", type=str, required=True)
    parser.add_argument("--config", type=str, required=True)
    parser.add_argument("--output", type=str, default="output.json")
    args=parser.parse_args()
    with open(args.config, 'r') as f:
        config=json.load(f)
    raw_profiles=[]
    csv_extractor=CSVExtractor(trust_score=0.8)
    txt_extractor=TXTExtractor(trust_score=0.5)
    json_extractor=ATSJSONExtractor(trust_score=0.9)
    for filename in os.listdir(args.inputs):
        filepath=os.path.join(args.inputs, filename)
        if filename.endswith(".csv"):
            raw_profiles.extend(csv_extractor.extract(filepath))
        elif filename.endswith(".txt"):
            raw_profiles.extend(txt_extractor.extract(filepath))
        elif filename.endswith(".json"):
            raw_profiles.extend(json_extractor.extract(filepath))
    grouped={}
    for p in raw_profiles:
        key=p.full_name.lower() if p.full_name else "unknown"
        if key not in grouped:
            grouped[key]=[]
        grouped[key].append(p)
    merger=ProfileMerger()
    projector=Projector(config)
    final_output=[]
    for name, profiles in grouped.items():
        canonical=merger.merge(profiles)
        try:
            projected=projector.project(canonical)
            final_output.append(projected)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
    with open(args.output, 'w') as f:
        json.dump(final_output, f, indent=2)

if __name__=="__main__":
    main()
