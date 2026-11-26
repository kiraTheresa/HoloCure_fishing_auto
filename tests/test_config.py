"""config 模块单元测试：验证配置项的一致性。"""

import os

import config


def test_template_names_match_key_mapping():
    """每个模板都必须有对应的按键映射。"""
    assert set(config.TEMPLATE_NAMES) == set(config.TEMPLATE_TO_KEY.keys())


def test_key_mapping_covers_all_keys():
    """按键映射中的每个按键都必须有对应的虚拟键码。"""
    assert set(config.TEMPLATE_TO_KEY.values()) == set(config.KEY_CODE.keys())


def test_trigger_zone_valid():
    """触发区域必须是合法矩形。"""
    assert config.TRIGGER_ZONE["x2"] > config.TRIGGER_ZONE["x1"]
    assert config.TRIGGER_ZONE["y2"] > config.TRIGGER_ZONE["y1"]


def test_template_dir_exists():
    """模板目录必须存在。"""
    assert os.path.isdir(config.TEMPLATE_DIR)
