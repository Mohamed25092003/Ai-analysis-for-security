import json

from controllers.BaseController import BaseController
from models.schemas.DataSchema import DataSchema
import ipaddress
from models.db.AssetModel import  Asset
from datetime import datetime
import os

class PreprocessingController(BaseController):
    def __init__(self):
        super().__init__()

 
    def check_file_extension(self, file_path: str) -> bool:
        _, ext = os.path.splitext(file_path)
        print(f"Extension: {ext}")
        return ext.lower() in [".json"]

    def preprocess_data(self, data):
        validated_data = []
        for item in data:
            try:
                validated_item = DataSchema(**item)
                validated_data.append(validated_item.model_dump(mode="json"))  
            except Exception as e:
                print(f"Validation error for item {item}: {e}")
        
        return validated_data


    def validate_ip(self, data: list) -> list:
        valid_ips = []
        for item in data:
            if item.get("type") == "ip_address":
                ip_str = item.get("value", "")
                try:
                    ip_obj = ipaddress.ip_address(ip_str)

                    valid_ips.append(item)
                except ValueError as e:
                    print(f"Invalid IP skipped — '{ip_str}': {e}")
            else:
                valid_ips.append(item)
 
        return valid_ips
    
    def check_duplicate(self, data: list) -> list:
        unique_data = []
        seen = set()
        duplicate_data = []
        for item in data:
            identifier = (item.get("type"), item.get("value"))
            if identifier not in seen:
                seen.add(identifier)
                unique_data.append(item)
            else:
                duplicate_data.append(item)
               
        return (duplicate_data, unique_data)
    
  
    def merge_duplicates(self, unique_data: list, duplicate_data: list) -> list:
        for item in duplicate_data:
            existing_item = next((x for x in unique_data if x["type"] == item["type"] and x["value"] == item["value"]), None)
            if existing_item:
                # Re-activate if stale
                if existing_item.get("status") == "stale":
                    existing_item["status"] = "active"

                # Update last_seen only if different and incoming is newer
                existing_last_seen = existing_item.get("last_seen")
                incoming_last_seen = item.get("last_seen")
                if existing_last_seen and incoming_last_seen and existing_last_seen != incoming_last_seen:
                    existing_item["last_seen"] = max(existing_last_seen, incoming_last_seen)

                # Merge tags only if incoming is not empty and different
                incoming_tags = item.get("tags", [])
                if incoming_tags and set(incoming_tags) != set(existing_item.get("tags", [])):
                    existing_item["tags"] = list(set(existing_item.get("tags", []) + incoming_tags))

                # Merge metadata only if incoming is not empty and different
                incoming_metadata = item.get("metadata", {})
                if incoming_metadata and incoming_metadata != existing_item.get("metadata", {}):
                    existing_item["metadata"] = {**existing_item.get("metadata", {}), **incoming_metadata}

                # Update source only if different
                if item.get("source") and item.get("source") != existing_item.get("source"):
                    existing_item["source"] = item.get("source")

                # Update status only if different and not overwriting active with stale
                incoming_status = item.get("status")
                if incoming_status and incoming_status != existing_item.get("status"):
                    if not (incoming_status == "stale" and existing_item.get("status") == "active"):
                        existing_item["status"] = incoming_status

        return unique_data
    def store_data(self, data: list) -> dict:
        db = self.db
        created = 0
        updated = 0

        try:
            for item in data:
                existing = db.query(Asset).filter(Asset.id == item["id"]).first()

                if existing:
                    existing.status     = item["status"]
                    existing.tags       = item["tags"]
                    existing.asset_meta   = item["metadata"]
                    existing.source     = item["source"]
                    existing.last_seen  = datetime.fromisoformat(item["last_seen"]) if item.get("last_seen") else datetime.utcnow()
                    updated += 1
                else:
                    db.add(Asset(
                        id         = item["id"],
                        type       = item["type"],
                        value      = item["value"],
                        status     = item["status"],
                        source     = item["source"],
                        tags       = item["tags"],
                        asset_meta   = item["metadata"],
                        first_seen = datetime.fromisoformat(item["first_seen"]) if item.get("first_seen") else datetime.utcnow(),
                        last_seen  = datetime.fromisoformat(item["last_seen"]) if item.get("last_seen") else datetime.utcnow(),
                    ))
                    created += 1

            db.commit()

        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()

        return {"created": created, "updated": updated}