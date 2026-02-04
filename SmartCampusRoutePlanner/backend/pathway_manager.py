"""
Campus Handler Admin Module - Backend
======================================

Manages blocked pathways and construction zones.
Campus handlers can dynamically block/unblock pathways without code changes.
"""

from dataclasses import dataclass, asdict
from typing import Dict, Set, Tuple, List
from datetime import datetime
import json
from pathlib import Path


@dataclass
class BlockedPathway:
    """Represents a blocked pathway due to construction."""
    pathway_id: str  # Format: "1-2" or "2-1" (sorted)
    building1_id: int
    building2_id: int
    reason: str  # "Construction", "Maintenance", "Emergency", etc.
    blocked_by: str  # Campus handler name
    blocked_at: str  # ISO timestamp
    expected_unblock: str  # Expected date/time or duration in minutes
    unblock_time: str = None  # Actual timestamp when pathway should auto-unblock
    notes: str = ""


class PathwayBlockManager:
    """
    Manages blocked pathways and construction zones.
    Provides persistent storage of blocked pathways.
    """
    
    def __init__(self, data_dir: str = "data"):
        """Initialize the pathway block manager."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.blocked_file = self.data_dir / "blocked_pathways.json"
        self.blocked_pathways: Dict[str, BlockedPathway] = {}
        
        # Load existing blocked pathways
        self._load_blocked_pathways()
    
    def _load_blocked_pathways(self):
        """Load blocked pathways from file."""
        if self.blocked_file.exists():
            try:
                with open(self.blocked_file, 'r') as f:
                    data = json.load(f)
                    for pathway_id, pathway_data in data.items():
                        self.blocked_pathways[pathway_id] = BlockedPathway(**pathway_data)
                print(f"[OK] Loaded {len(self.blocked_pathways)} blocked pathways")
            except Exception as e:
                print(f"[ERROR] Failed to load blocked pathways: {e}")
                self.blocked_pathways = {}
        else:
            self.blocked_pathways = {}
    
    def _save_blocked_pathways(self):
        """Save blocked pathways to file."""
        try:
            data = {
                pathway_id: asdict(pathway)
                for pathway_id, pathway in self.blocked_pathways.items()
            }
            with open(self.blocked_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"[ERROR] Failed to save blocked pathways: {e}")
    
    def _normalize_pathway(self, building1_id: int, building2_id: int) -> str:
        """
        Create normalized pathway ID (sorted order).
        Both (1,2) and (2,1) map to "1-2"
        """
        b1, b2 = sorted([building1_id, building2_id])
        return f"{b1}-{b2}"
    
    def block_pathway(self, building1_id: int, building2_id: int, 
                     reason: str, blocked_by: str, expected_unblock: str,
                     duration_minutes: int = None, notes: str = "") -> Dict:
        """
        Block a pathway due to construction/maintenance.
        
        Args:
            building1_id: First building ID
            building2_id: Second building ID
            reason: Reason for blocking ("Construction", "Maintenance", etc.)
            blocked_by: Name of campus handler blocking it
            expected_unblock: Expected date/time when unblocked (for display)
            duration_minutes: Auto-unblock after this many minutes (optional)
            notes: Additional notes
            
        Returns:
            Response dictionary with status
        """
        from datetime import datetime, timedelta
        
        pathway_id = self._normalize_pathway(building1_id, building2_id)
        
        if pathway_id in self.blocked_pathways:
            return {
                'success': False,
                'message': f'Pathway {pathway_id} is already blocked',
                'pathway_id': pathway_id
            }
        
        # Calculate auto-unblock time if duration is specified
        unblock_time = None
        if duration_minutes:
            unblock_time = (datetime.now() + timedelta(minutes=duration_minutes)).isoformat()
        
        # Create new blocked pathway record
        blocked = BlockedPathway(
            pathway_id=pathway_id,
            building1_id=min(building1_id, building2_id),
            building2_id=max(building1_id, building2_id),
            reason=reason,
            blocked_by=blocked_by,
            blocked_at=datetime.now().isoformat(),
            expected_unblock=expected_unblock,
            unblock_time=unblock_time,
            notes=notes
        )
        
        self.blocked_pathways[pathway_id] = blocked
        self._save_blocked_pathways()
        
        return {
            'success': True,
            'message': f'Pathway {pathway_id} blocked successfully',
            'pathway_id': pathway_id,
            'blocked_pathway': asdict(blocked)
        }
    
    def unblock_pathway(self, building1_id: int, building2_id: int,
                       unblocked_by: str = "") -> Dict:
        """
        Unblock a pathway when construction/maintenance is complete.
        
        Args:
            building1_id: First building ID
            building2_id: Second building ID
            unblocked_by: Name of campus handler unblocking it
            
        Returns:
            Response dictionary with status
        """
        pathway_id = self._normalize_pathway(building1_id, building2_id)
        
        if pathway_id not in self.blocked_pathways:
            return {
                'success': False,
                'message': f'Pathway {pathway_id} is not blocked',
                'pathway_id': pathway_id
            }
        
        blocked_pathway = self.blocked_pathways.pop(pathway_id)
        self._save_blocked_pathways()
        
        return {
            'success': True,
            'message': f'Pathway {pathway_id} unblocked successfully',
            'pathway_id': pathway_id,
            'previously_blocked': asdict(blocked_pathway),
            'unblocked_at': datetime.now().isoformat(),
            'unblocked_by': unblocked_by
        }
    
    def get_all_blocked_pathways(self) -> Dict:
        """
        Get all currently blocked pathways.
        Auto-unblocks any pathways that have exceeded their duration.
        
        Returns:
            Dictionary of all blocked pathways
        """
        # Check for auto-unblocks first
        self.check_auto_unblocks()
        
        return {
            pathway_id: asdict(pathway)
            for pathway_id, pathway in self.blocked_pathways.items()
        }
    
    def is_pathway_blocked(self, building1_id: int, building2_id: int) -> bool:
        """
        Check if a pathway is blocked.
        Auto-unblocks expired pathways before checking.
        
        Args:
            building1_id: First building ID
            building2_id: Second building ID
            
        Returns:
            True if pathway is blocked, False otherwise
        """
        # Check for auto-unblocks first
        self.check_auto_unblocks()
        
        pathway_id = self._normalize_pathway(building1_id, building2_id)
        return pathway_id in self.blocked_pathways
    
    def check_auto_unblocks(self):
        """
        Check for pathways that should be auto-unblocked based on their unblock_time.
        Automatically unblocks expired pathways.
        """
        from datetime import datetime
        
        current_time = datetime.now()
        pathways_to_unblock = []
        
        for pathway_id, blocked_pathway in self.blocked_pathways.items():
            if blocked_pathway.unblock_time:
                try:
                    unblock_time = datetime.fromisoformat(blocked_pathway.unblock_time)
                    if current_time >= unblock_time:
                        pathways_to_unblock.append(pathway_id)
                        print(f"[AUTO-UNBLOCK] Pathway {pathway_id} auto-unblocked (time expired)")
                except Exception as e:
                    print(f"[ERROR] Failed to parse unblock_time for pathway {pathway_id}: {e}")
        
        # Unblock expired pathways
        for pathway_id in pathways_to_unblock:
            self.blocked_pathways.pop(pathway_id)
        
        if pathways_to_unblock:
            self._save_blocked_pathways()
    
    def get_blocked_pathway_info(self, building1_id: int, building2_id: int) -> Dict:
        """
        Get information about a blocked pathway.
        
        Args:
            building1_id: First building ID
            building2_id: Second building ID
            
        Returns:
            Blocked pathway information or None if not blocked
        """
        pathway_id = self._normalize_pathway(building1_id, building2_id)
        if pathway_id in self.blocked_pathways:
            return asdict(self.blocked_pathways[pathway_id])
        return None
    
    def get_blocked_pathways_count(self) -> int:
        """Get count of currently blocked pathways."""
        return len(self.blocked_pathways)
    
    def get_pathways_by_reason(self, reason: str) -> Dict:
        """Get all blocked pathways with specific reason."""
        return {
            pathway_id: asdict(pathway)
            for pathway_id, pathway in self.blocked_pathways.items()
            if pathway.reason.lower() == reason.lower()
        }
    
    def get_campus_status(self) -> Dict:
        """
        Get overall campus connectivity status.
        
        Returns:
            Status report including blocked pathways summary
        """
        if not self.blocked_pathways:
            status = "FULLY OPERATIONAL"
            severity = "green"
        elif len(self.blocked_pathways) == 1:
            status = "MINOR DISRUPTION"
            severity = "yellow"
        else:
            status = "MAJOR DISRUPTION"
            severity = "red"
        
        # Group by reason
        by_reason = {}
        for pathway in self.blocked_pathways.values():
            if pathway.reason not in by_reason:
                by_reason[pathway.reason] = 0
            by_reason[pathway.reason] += 1
        
        return {
            'status': status,
            'severity': severity,
            'blocked_pathways_count': len(self.blocked_pathways),
            'by_reason': by_reason,
            'blocked_pathways': self.get_all_blocked_pathways()
        }
