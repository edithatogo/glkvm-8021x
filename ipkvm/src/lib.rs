pub mod config;
pub mod coords;
pub mod creds;
pub mod drivers;
pub mod mcp;
pub mod policy;
pub mod vision;

// reqwest 0.12 rustls-tls uses ring; avoids cmake/aws-lc build dependency.
#[allow(deprecated)]
pub fn init_tls_provider() {
    let _ = rustls::crypto::ring::default_provider().install_default();
}
