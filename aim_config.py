"""
Safe Gaming Aim Assist Configuration Module

This module provides a secure configuration system for gaming aim assist settings.
It includes input validation, safe value ranges, and error handling to prevent
invalid or potentially harmful configurations.
"""

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class AimProfile:
    """
    Safe aim assist configuration profile for gaming.
    
    All values are validated against safe ranges to prevent cheating
    or game-breaking configurations.
    """
    
    # Safe value ranges (tuples: min, max)
    LOCK_STRENGTH_RANGE = (0.0, 1.0)
    RECOIL_COMP_X_RANGE = (0.0, 1.0)
    RECOIL_COMP_Y_RANGE = (0.0, 1.0)
    FOV_RANGE = (30, 120)
    ASSIST_SMOOTHING_RANGE = (0.0, 1.0)
    
    name: str
    lock_strength: float
    recoil_comp_x: float
    recoil_comp_y: float = 0.45
    fov: int = 60
    assist_smoothing: float
    
    def __post_init__(self):
        """Validate all configuration values after initialization."""
        self._validate()
    
    def _validate(self) -> None:
        """
        Validate all configuration parameters.
        
        Raises:
            ValueError: If any parameter is outside safe ranges.
        """
        validations = [
            (self.lock_strength, self.LOCK_STRENGTH_RANGE, "lock_strength"),
            (self.recoil_comp_x, self.RECOIL_COMP_X_RANGE, "recoil_comp_x"),
            (self.recoil_comp_y, self.RECOIL_COMP_Y_RANGE, "recoil_comp_y"),
            (self.fov, self.FOV_RANGE, "fov"),
            (self.assist_smoothing, self.ASSIST_SMOOTHING_RANGE, "assist_smoothing"),
        ]
        
        for value, (min_val, max_val), param_name in validations:
            if not (min_val <= value <= max_val):
                raise ValueError(
                    f"Invalid {param_name}: {value}. "
                    f"Must be between {min_val} and {max_val}."
                )
        
        if not self.name or not isinstance(self.name, str):
            raise ValueError("Profile name must be a non-empty string.")
        
        logger.info(f"Profile '{self.name}' validated successfully.")
    
    def clamp_value(self, param_name: str, value: float) -> float:
        """
        Clamp a value to its safe range.
        
        Args:
            param_name: Name of the parameter
            value: Value to clamp
            
        Returns:
            Clamped value within safe range
        """
        ranges = {
            'lock_strength': self.LOCK_STRENGTH_RANGE,
            'recoil_comp_x': self.RECOIL_COMP_X_RANGE,
            'recoil_comp_y': self.RECOIL_COMP_Y_RANGE,
            'fov': self.FOV_RANGE,
            'assist_smoothing': self.ASSIST_SMOOTHING_RANGE,
        }
        
        if param_name not in ranges:
            raise ValueError(f"Unknown parameter: {param_name}")
        
        min_val, max_val = ranges[param_name]
        clamped = max(min_val, min(value, max_val))
        
        if clamped != value:
            logger.warning(
                f"Value {value} for {param_name} clamped to {clamped}"
            )
        
        return clamped
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert profile to dictionary."""
        return {
            'name': self.name,
            'lock_strength': self.lock_strength,
            'recoil_comp_x': self.recoil_comp_x,
            'recoil_comp_y': self.recoil_comp_y,
            'fov': self.fov,
            'assist_smoothing': self.assist_smoothing,
        }
    
    def to_json(self) -> str:
        """Convert profile to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


class AimConfigManager:
    """Manages loading, saving, and validating aim configurations."""
    
    def __init__(self, config_dir: Optional[str] = None):
        """
        Initialize the configuration manager.
        
        Args:
            config_dir: Directory to store configuration files (default: current directory)
        """
        self.config_dir = Path(config_dir or ".")
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.profiles: Dict[str, AimProfile] = {}
        logger.info(f"Configuration manager initialized at {self.config_dir}")
    
    def create_profile(
        self,
        name: str,
        lock_strength: float,
        recoil_comp_x: float,
        recoil_comp_y: float = 0.45,
        fov: int = 60,
        assist_smoothing: float = 0.75,
    ) -> AimProfile:
        """
        Create a new aim profile with validation.
        
        Args:
            name: Profile name
            lock_strength: Lock strength value (0.0-1.0)
            recoil_comp_x: X-axis recoil compensation (0.0-1.0)
            recoil_comp_y: Y-axis recoil compensation (0.0-1.0)
            fov: Field of view (30-120)
            assist_smoothing: Assist smoothing (0.0-1.0)
            
        Returns:
            Validated AimProfile
            
        Raises:
            ValueError: If any value is outside safe ranges
        """
        try:
            profile = AimProfile(
                name=name,
                lock_strength=lock_strength,
                recoil_comp_x=recoil_comp_x,
                recoil_comp_y=recoil_comp_y,
                fov=fov,
                assist_smoothing=assist_smoothing,
            )
            self.profiles[name] = profile
            logger.info(f"Profile '{name}' created successfully.")
            return profile
        except ValueError as e:
            logger.error(f"Failed to create profile '{name}': {e}")
            raise
    
    def load_profile_from_json(self, file_path: str) -> AimProfile:
        """
        Load a profile from a JSON file.
        
        Args:
            file_path: Path to JSON configuration file
            
        Returns:
            Loaded and validated AimProfile
            
        Raises:
            FileNotFoundError: If file doesn't exist
            json.JSONDecodeError: If file is invalid JSON
            ValueError: If profile data is invalid
        """
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            profile = AimProfile(**data)
            self.profiles[profile.name] = profile
            logger.info(f"Profile loaded from {file_path}")
            return profile
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {file_path}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in {file_path}: {e}")
            raise
        except (TypeError, ValueError) as e:
            logger.error(f"Invalid profile data: {e}")
            raise
    
    def save_profile(self, profile: AimProfile, file_path: Optional[str] = None) -> str:
        """
        Save a profile to a JSON file.
        
        Args:
            profile: AimProfile to save
            file_path: Path to save to (default: config_dir/profile_name.json)
            
        Returns:
            Path to saved file
        """
        if file_path is None:
            file_path = self.config_dir / f"{profile.name}.json"
        else:
            file_path = Path(file_path)
        
        try:
            with open(file_path, 'w') as f:
                f.write(profile.to_json())
            logger.info(f"Profile saved to {file_path}")
            return str(file_path)
        except IOError as e:
            logger.error(f"Failed to save profile: {e}")
            raise
    
    def get_profile(self, name: str) -> Optional[AimProfile]:
        """Get a profile by name."""
        return self.profiles.get(name)
    
    def list_profiles(self) -> Dict[str, AimProfile]:
        """Get all loaded profiles."""
        return self.profiles.copy()


def main():
    """Example usage of the safe gaming aim configuration system."""
    
    # Create manager
    manager = AimConfigManager("./configs")
    
    # Create a safe profile
    try:
        mobile_profile = manager.create_profile(
            name="MOBILE_CQB",
            lock_strength=0.65,
            recoil_comp_x=0.45,
            recoil_comp_y=0.45,
            fov=60,
            assist_smoothing=0.75,
        )
        print(f"✓ Profile created: {mobile_profile.name}")
        print(mobile_profile.to_json())
        
        # Save the profile
        manager.save_profile(mobile_profile)
        
        # Try to create an invalid profile (this will fail safely)
        print("\n--- Testing validation ---")
        invalid_profile = manager.create_profile(
            name="INVALID",
            lock_strength=1.5,  # Too high!
            recoil_comp_x=0.5,
            fov=60,
            assist_smoothing=0.75,
        )
    except ValueError as e:
        print(f"✗ Validation error (as expected): {e}")


if __name__ == "__main__":
    main()
