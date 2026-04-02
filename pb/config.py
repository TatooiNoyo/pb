import json
import os
from xdg import BaseDirectory
import yaml


config = {}


def _parse_mongo(val):
    if isinstance(val, dict):
        return val
    if isinstance(val, str):
        return val
    return {"host": "localhost", "port": 27017}


def _env_override():
    env_mappings = {
        "PB_MONGO": "MONGO",
        "PB_MONGO_DATABASE": "MONGO_DATABASE",
        "PB_VARNISH_BASE": "VARNISH_BASE",
        "PB_CDN_PREFIX": "CDN_PREFIX",
        "PB_DEFAULT_NAMESPACE": "DEFAULT_NAMESPACE",
    }
    for env_key, config_key in env_mappings.items():
        value = os.environ.get(env_key)
        if value is not None:
            if config_key == "MONGO":
                if value.startswith("mongodb://"):
                    config[config_key] = value
                else:
                    try:
                        config[config_key] = json.loads(value)
                    except json.JSONDecodeError:
                        config[config_key] = {"host": value}
            else:
                config[config_key] = value


def load_config(app, filename):
    config.clear()
    for filename in BaseDirectory.load_config_paths("pb", filename):
        with open(filename) as f:
            obj = yaml.load(f, Loader=yaml.SafeLoader)
            if obj:
                config.update(obj)
    _env_override()
    if app:
        app.config.from_mapping(config)
    return config
