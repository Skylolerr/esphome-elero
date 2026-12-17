"""RadioLib dependency and build-flag contract for both firmware frameworks."""

import asyncio
from unittest.mock import AsyncMock, Mock

from conftest import make_time_period

from components import elero


def test_radiolib_version_and_cc1101_build_flags(monkeypatch):
    libraries = []
    flags = []
    monkeypatch.setattr(elero.cg, "new_Pvariable", Mock())
    monkeypatch.setattr(elero.cg, "register_component", AsyncMock())
    monkeypatch.setattr(elero.spi, "register_spi_device", AsyncMock())
    monkeypatch.setattr(elero.cg, "gpio_pin_expression", AsyncMock())
    monkeypatch.setattr(elero.cg, "add", Mock())
    monkeypatch.setattr(elero.cg, "add_library", lambda *args: libraries.append(args))
    monkeypatch.setattr(elero.cg, "add_build_flag", flags.append)
    monkeypatch.setattr(type(elero.CORE), "is_esp32", property(lambda self: False))
    # Listener allocation is unrelated to this dependency contract.
    from esphome.components import logger

    monkeypatch.setattr(logger, "request_log_listener", Mock())

    asyncio.run(
        elero.to_code(
            {
                "id": "test_hub",
                "gdo0_pin": {},
                "freq0": 0x7A,
                "freq1": 0x71,
                "freq2": 0x21,
                "send_repeats": 1,
                "send_delay": make_time_period(0),
                "dedup_window": make_time_period(0),
            }
        )
    )

    assert ("jgromes/RadioLib", "8.0.0") in libraries
    assert ("SPI", None) in libraries  # Arduino framework SPI include path
    assert "-DRADIOLIB_EXCLUDE_CC1101=1" not in flags
    assert "-DRADIOLIB_EXCLUDE_LR2021=1" in flags
    assert "-DRADIOLIB_EXCLUDE_ADSB=1" in flags
    assert "-DRADIOLIB_EXCLUDE_SSDV=1" in flags
    assert "-DRADIOLIB_EXCLUDE_LORAWAN=1" in flags
    assert "-DRADIOLIB_EXCLUDE_SX126X=1" in flags
    assert "-DRADIOLIB_EXCLUDE_SX127X=1" in flags


def test_radiolib_reincludes_ledc_on_esp32(monkeypatch):
    """RadioLib's ESP-IDF HAL includes driver/ledc.h, which ESPHome excludes by default."""
    included = []
    monkeypatch.setattr(elero.cg, "new_Pvariable", Mock())
    monkeypatch.setattr(elero.cg, "register_component", AsyncMock())
    monkeypatch.setattr(elero.spi, "register_spi_device", AsyncMock())
    monkeypatch.setattr(elero.cg, "gpio_pin_expression", AsyncMock())
    monkeypatch.setattr(elero.cg, "add", Mock())
    monkeypatch.setattr(elero.cg, "add_library", Mock())
    monkeypatch.setattr(elero.cg, "add_build_flag", Mock())
    monkeypatch.setattr(type(elero.CORE), "is_esp32", property(lambda self: True))
    from esphome.components import esp32, logger

    monkeypatch.setattr(logger, "request_log_listener", Mock())
    monkeypatch.setattr(esp32, "include_builtin_idf_component", included.append)

    asyncio.run(
        elero.to_code(
            {
                "id": "test_hub",
                "gdo0_pin": {},
                "freq0": 0x7A,
                "freq1": 0x71,
                "freq2": 0x21,
                "send_repeats": 1,
                "send_delay": make_time_period(0),
                "dedup_window": make_time_period(0),
            }
        )
    )

    assert "esp_driver_ledc" in included
