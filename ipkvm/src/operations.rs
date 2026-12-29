use crate::config::{BackendKind, Capability, FleetConfig, HostEntry};
use serde::Serialize;
use serde_json::{Value, json};

/// Device-list data shared by the CLI and MCP adapters. This operation only
/// reads the supplied configuration; it never resolves credentials or a backend.
#[derive(Debug, Serialize)]
pub struct DeviceList {
    pub devices: Vec<DeviceSummary>,
}

#[derive(Debug, Serialize)]
pub struct DeviceSummary {
    pub id: String,
    pub driver: BackendKind,
    pub aliases: Vec<String>,
    pub hosts: Vec<HostEntry>,
    pub capabilities: Vec<Capability>,
}

pub fn list_devices(cfg: &FleetConfig) -> DeviceList {
    DeviceList {
        devices: cfg
            .devices
            .iter()
            .map(|device| DeviceSummary {
                id: device.id.clone(),
                driver: device.driver,
                aliases: device.aliases.clone(),
                hosts: device.hosts.clone(),
                capabilities: device.effective_capabilities(&cfg.defaults),
            })
            .collect(),
    }
}

/// The v1 CLI envelope is currently implemented only for device.list.
#[derive(Debug, Serialize)]
pub struct CliDeviceList {
    #[serde(rename = "schemaVersion")]
    schema_version: &'static str,
    operation: &'static str,
    #[serde(flatten)]
    outcome: DeviceListOutcome,
}

#[derive(Debug, Serialize)]
#[serde(tag = "outcome", rename_all = "lowercase")]
enum DeviceListOutcome {
    Success { data: DeviceList },
    Error { error: ConfigurationError },
}

#[derive(Debug, Serialize)]
struct ConfigurationError {
    code: &'static str,
    message: &'static str,
}

impl CliDeviceList {
    pub fn success(data: DeviceList) -> Self {
        Self {
            schema_version: "ipkvm-cli/v1",
            operation: "device.list",
            outcome: DeviceListOutcome::Success { data },
        }
    }

    pub fn configuration_error() -> Self {
        Self {
            schema_version: "ipkvm-cli/v1",
            operation: "device.list",
            outcome: DeviceListOutcome::Error {
                error: ConfigurationError {
                    code: "configuration_error",
                    message: "Could not load or validate the device configuration",
                },
            },
        }
    }
}

/// Published data schema. The subprocess contract test binds this catalogue
/// value to schemas/device-list-result-v1.json.
pub fn device_list_schema() -> Value {
    json!({
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "urn:ipkvm:device-list-result:v1",
        "title": "Configured device list result v1",
        "type": "object",
        "required": [
            "devices"
        ],
        "additionalProperties": false,
        "properties": {
            "devices": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": [
                        "id",
                        "driver",
                        "aliases",
                        "hosts",
                        "capabilities"
                    ],
                    "additionalProperties": false,
                    "properties": {
                        "id": {
                            "type": "string"
                        },
                        "driver": {
                            "type": "string",
                            "enum": [
                                "glkvm",
                                "pikvm",
                                "blikvm",
                                "jetkvm",
                                "nanokvm",
                                "tinypilot"
                            ]
                        },
                        "aliases": {
                            "type": "array",
                            "items": {
                                "type": "string"
                            }
                        },
                        "hosts": {
                            "type": "array",
                            "items": {
                                "oneOf": [
                                    {
                                        "type": "string"
                                    },
                                    {
                                        "type": "object",
                                        "required": [
                                            "host",
                                            "tls_verify"
                                        ],
                                        "additionalProperties": false,
                                        "properties": {
                                            "host": {
                                                "type": "string"
                                            },
                                            "tls_verify": {
                                                "type": [
                                                    "boolean",
                                                    "null"
                                                ]
                                            }
                                        }
                                    }
                                ]
                            }
                        },
                        "capabilities": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "enum": [
                                    "read",
                                    "input",
                                    "power",
                                    "observe",
                                    "operate",
                                    "interrupt",
                                    "mutate",
                                    "destroy"
                                ]
                            }
                        }
                    }
                }
            }
        }
    })
}
