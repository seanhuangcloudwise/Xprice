"""
集成脚本：data_loader.py

将 data/collected 中的采集数据与 data/raw 中的用户输入合并为 market-context
"""

from pathlib import Path
import yaml
import json
from typing import Dict, Any, List


class CollectedDataLoader:
    """Load and consolidate agent-collected data"""
    
    def __init__(self, data_dir: Path = Path("data")):
        self.data_dir = data_dir
        self.collected_dir = data_dir / "collected"
        self.artifacts_dir = data_dir / "artifacts"
    
    def load_competitors(self) -> List[Dict[str, Any]]:
        """Load all competitor data from direct/ and indirect/ subdirs"""
        competitors = []
        
        for category in ["direct", "indirect"]:
            dir_path = self.collected_dir / "competitor" / category
            for yaml_file in dir_path.glob("*.yaml"):
                if yaml_file.name.startswith("_") or yaml_file.name.startswith("template"):
                    continue
                
                with open(yaml_file) as f:
                    data = yaml.safe_load(f)
                    # Transform to schema format
                    competitor = {
                        "competitor": data.get("competitor_name", "Unknown"),
                        "product_name": data.get("product_name", ""),
                        "price": data.get("pricing", {}).get("suggested_price", 0),
                        "pricing_model": data.get("pricing", {}).get("pricing_model", ""),
                        "features_included": data.get("features", []),
                        "discount_patterns": data.get("pricing", {}).get("typical_discount", 0),
                        "source": {
                            "source_type": data.get("_metadata", {}).get("source_type", "public"),
                            "source_url": data.get("_metadata", {}).get("source_url", ""),
                            "collected_at": data.get("_metadata", {}).get("collected_at", ""),
                            "confidence": data.get("_metadata", {}).get("confidence", 0),
                        }
                    }
                    competitors.append(competitor)
        
        return competitors
    
    def load_market_profiles(self) -> Dict[str, Dict[str, Any]]:
        """Load market sizing profile for each segment."""
        market_data: Dict[str, Dict[str, Any]] = {}
        
        for yaml_file in (self.collected_dir / "market").glob("*.yaml"):
            if yaml_file.name.startswith("_") or yaml_file.name == "market-sizing-summary.yaml":
                continue
            
            with open(yaml_file) as f:
                data = yaml.safe_load(f)
                if "segment_id" in data:
                    segment_id = data["segment_id"]
                    market_value = data.get("market_value", {})
                    growth = data.get("growth", {})
                    metadata = data.get("_metadata", {})
                    market_data[segment_id] = {
                        "market_size": market_value.get("total_addressable_value", 0),
                        "serviceable_addressable_value": market_value.get("serviceable_addressable_value", 0),
                        "serviceable_obtainable_value": market_value.get("serviceable_obtainable_value", 0),
                        "growth": {
                            "cagr_3y": growth.get("cagr_3y"),
                            "cagr_5y": growth.get("cagr_5y"),
                        },
                        "source": {
                            "source_type": metadata.get("source_type", "public"),
                            "source_url": metadata.get("source_url", ""),
                            "collected_at": metadata.get("collected_at", ""),
                            "confidence": metadata.get("confidence", 0),
                            "notes": data.get("_metadata", {}).get("source_note", ""),
                        },
                        "notes": data.get("notes", []),
                    }
        
        return market_data
    
    def load_industry_benchmarks(self) -> Dict[str, Any]:
        """Load industry benchmark data"""
        benchmarks_file = self.collected_dir / "industry" / "benchmarks.yaml"
        
        if benchmarks_file.exists():
            with open(benchmarks_file) as f:
                data = yaml.safe_load(f)

                # Prefer the data-center-specific benchmark scope when available.
                # Fall back to legacy flat structure for backward compatibility.
                selected_scope = "data_center_inspection_robot"
                benchmark_data = data.get(selected_scope)
                if not benchmark_data:
                    selected_scope = "flat"
                    benchmark_data = data

                cost_structure = benchmark_data.get("cost_structure", {})
                return {
                    "benchmark_scope": selected_scope,
                    "avg_gross_margin": benchmark_data.get("gross_margin", {}).get("value", 0.30),
                    "avg_net_margin": benchmark_data.get("net_margin", {}).get("value", 0.15),
                    "market_growth_rate": benchmark_data.get("market_growth", {}).get("cagr_value", 0.25),
                    "cost_structure": {
                        "material_ratio": cost_structure.get("material_ratio", 0),
                        "labor_ratio": cost_structure.get("labor_ratio", 0),
                        "overhead_ratio": cost_structure.get("overhead_ratio", 0),
                    },
                    "source": {
                        "source_type": data.get("_metadata", {}).get("source_type", "public"),
                        "source_url": data.get("_metadata", {}).get("source_url", "local://data/collected/industry/benchmarks.yaml"),
                        "collected_at": data.get("_metadata", {}).get("collected_at", ""),
                        "confidence": data.get("_metadata", {}).get("confidence", 0.75),
                        "notes": " | ".join(data.get("notes", [])) if data.get("notes") else "",
                    }
                }
        return {"avg_gross_margin": 0.30}
    
    def load_wtp_summary(self) -> Dict[str, Any]:
        """Load WTP derivation summary"""
        wtp_file = self.collected_dir / "pricing" / "wtp-summary.yaml"
        
        if wtp_file.exists():
            with open(wtp_file) as f:
                return yaml.safe_load(f)
        return {}

    def refresh_wtp_summary(self) -> Path | None:
        """Recompute and persist collected/pricing/wtp-summary.yaml before consolidation."""
        try:
            from src.orchestration.generate_wtp_summary import generate_wtp_summary
        except ImportError:
            return None

        output_path = self.collected_dir / "pricing" / "wtp-summary.yaml"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        summary = generate_wtp_summary(self.data_dir)
        with open(output_path, "w", encoding="utf-8") as f:
            yaml.safe_dump(summary, f, allow_unicode=True, sort_keys=False)
        return output_path
    
    def load_procurement_data(self) -> Dict[str, Any]:
        """
        Load procurement (招采) data from government procurement platforms
        
        Returns aggregated historical pricing benchmarks by segment
        """
        procurement_data = {
            "segments": {},
            "metadata": {
                "source_type": "government_procurement",
                "sources": ["ccgp.gov.cn", "regional_trading_centers"],
            }
        }
        
        procurement_dir = self.collected_dir / "procurement"
        if not procurement_dir.exists():
            return procurement_data
        
        # Load segment-specific procurement projects
        for yaml_file in procurement_dir.glob("*.yaml"):
            stem = yaml_file.stem.strip()
            if stem.startswith("_") or stem.startswith("template") or stem.endswith(".example"):
                continue
            segment_id = stem.replace("-projects", "").replace(" ", "")
            
            with open(yaml_file) as f:
                data = yaml.safe_load(f)
                
                if data and "projects" in data:
                    # Extract pricing benchmarks
                    transaction_prices = [
                        p.get("transaction", {}).get("transaction_price", 0)
                        for p in data["projects"]
                        if p.get("transaction", {}).get("status") == "成交"
                    ]
                    
                    if transaction_prices:
                        procurement_data["segments"][segment_id] = {
                            "observed_prices": {
                                "low": min(transaction_prices),
                                "high": max(transaction_prices),
                                "average": sum(transaction_prices) / len(transaction_prices),
                                "count": len(transaction_prices),
                            },
                            "budget_stats": data.get("summary_statistics", {}),
                            "success_rate": data.get("summary_statistics", {}).get("successful_rate", 0),
                            "confidence": data.get("_metadata", {}).get("confidence", 0.75),
                            "source": {
                                "file": yaml_file.name,
                                "collected_at": data.get("_metadata", {}).get("collected_at", ""),
                                "data_period": data.get("data_period", ""),
                            }
                        }
        
        # Load summary if available
        summary_file = procurement_dir / "procurement-summary.yaml"
        if summary_file.exists():
            with open(summary_file) as f:
                summary = yaml.safe_load(f)
                if summary:
                    procurement_data["summary"] = summary
        
        return procurement_data

    def _normalize_user_segments(self, user_input: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Normalize manual input into a single-segment list for downstream pricing methods."""
        if user_input.get("segments"):
            return [dict(segment) for segment in user_input.get("segments", [])]

        target_segment = {
            "segment_id": user_input.get("target_customer_id", "target-customer"),
            "segment_name": user_input.get("target_customer_name", "目标客户"),
            "price_sensitivity": user_input.get("price_sensitivity"),
            "market_size": user_input.get("market_size"),
            "source": {
                "source_type": user_input.get("target_customer_source_type", "public"),
                "source_url": user_input.get("target_customer_source_url", ""),
                "collected_at": user_input.get("target_customer_source_collected_at", ""),
                "confidence": user_input.get("target_customer_source_confidence", 0),
            },
        }
        return [target_segment]
    
    def consolidate_into_market_context(self, user_input: Dict[str, Any], auto_refresh_wtp: bool = True) -> Dict[str, Any]:
        """Merge collected data with user input into market-context structure"""

        if auto_refresh_wtp:
            self.refresh_wtp_summary()
        
        # Load all collected data
        competitors = self.load_competitors()
        market_profiles = self.load_market_profiles()
        benchmarks = self.load_industry_benchmarks()
        wtp_summary = self.load_wtp_summary()
        procurement_data = self.load_procurement_data()
        
        # Start with user input
        market_context = dict(user_input)
        market_context["segments"] = self._normalize_user_segments(user_input)
        
        # Add competitor prices
        market_context["competitor_prices"] = competitors
        
        wtp_segments = {
            segment.get("segment_id"): segment
            for segment in wtp_summary.get("segments", [])
            if segment.get("segment_id")
        }

        for segment in market_context["segments"]:
            segment_id = segment.get("segment_id")

            # Market sizing should not depend on WTP data being present.
            if segment_id in market_profiles:
                market_profile = market_profiles[segment_id]
                segment["market_size"] = market_profile["market_size"]
                segment["market_profile"] = market_profile

            # WTP derivation is optional and only applied when available.
            wtp_segment = wtp_segments.get(segment_id)
            if not wtp_segment and len(wtp_segments) == 1:
                wtp_segment = next(iter(wtp_segments.values()))
            if wtp_segment:
                segment["avg_willingness_to_pay"] = wtp_segment.get("avg_willingness_to_pay")

            # Procurement benchmarks should also merge independently.
            if segment_id in procurement_data.get("segments", {}):
                procurement_bench = procurement_data["segments"][segment_id]
                segment["procurement_benchmarks"] = {
                    "observed_price_range": {
                        "low": procurement_bench["observed_prices"]["low"],
                        "high": procurement_bench["observed_prices"]["high"],
                        "average": procurement_bench["observed_prices"]["average"],
                        "sample_size": procurement_bench["observed_prices"]["count"],
                    },
                    "success_rate": procurement_bench["success_rate"],
                    "data_confidence": procurement_bench["confidence"],
                    "data_source": "government_procurement_platforms",
                    "collected_at": procurement_bench["source"]["collected_at"],
                }
        
        # Add industry benchmarks
        market_context["industry_benchmarks"] = benchmarks
        
        # Add procurement summary for later reference
        if "summary" in procurement_data:
            market_context["procurement_summary"] = procurement_data["summary"]
        
        # Add demand_signals placeholder (if not already present)
        if "demand_signals" not in market_context:
            market_context["demand_signals"] = {}
        
        return market_context
    
    def save_market_context(self, market_context: Dict[str, Any], filename: str = "market-context.json"):
        """Save consolidated market-context to artifacts"""
        output_path = self.artifacts_dir / filename
        
        with open(output_path, 'w') as f:
            json.dump(market_context, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Market context saved to {output_path}")
        return output_path


def main():
    """Main integration entry point"""
    from pathlib import Path
    
    # Load user input
    user_form_path = Path("data/raw/manual-input.user-form.yaml")
    with open(user_form_path) as f:
        user_input = yaml.safe_load(f)
    
    # Load collected data and consolidate
    loader = CollectedDataLoader()
    wtp_path = loader.refresh_wtp_summary()
    if wtp_path:
        print(f"🔄 Refreshed WTP summary: {wtp_path}")
    market_context = loader.consolidate_into_market_context(user_input, auto_refresh_wtp=False)
    
    # Save
    loader.save_market_context(market_context)

    # Default workflow convention: always generate pricing report from current data.
    try:
        from src.reporting.pricing_report_generator import generate_pricing_report

        report_path = generate_pricing_report(Path("data"))
        print(f"✅ Pricing report saved to {report_path}")
    except Exception as exc:
        print(f"⚠️ Pricing report generation skipped: {exc}")
    
    print("\n✅ Integration complete!")
    print(f"  - Competitors: {len(market_context.get('competitor_prices', []))} entries")
    print(f"  - Segments: {len(market_context.get('segments', []))} entries")


if __name__ == "__main__":
    main()
