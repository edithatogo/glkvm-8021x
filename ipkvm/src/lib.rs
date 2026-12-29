pub mod config;
pub mod coords;
pub mod creds;
pub mod drivers;
pub mod mcp;
pub mod operations;
pub mod policy;
pub mod tls;
pub mod vision;

pub fn init_tls_provider() {
    let _ = rustls::crypto::aws_lc_rs::default_provider().install_default();
}
