# Optional TPM / Secure-Element / PKCS#11 Key Storage

`glkvm-8021x` supports `chmod 600` credential/key files out of the box because stock GL.iNet Comet (RV1126BP Buildroot) firmware does not ship a hardware TPM or OpenSSL PKCS#11 engine by default.

When running on hardware with a TPM 2.0, ATECC608, or SoftHSM2/PKCS#11 module, you can keep EAP-TLS private keys non-exportable in hardware:

## Runtime Detection

```sh
# 1. Check wpa_supplicant PKCS#11 / OpenSSL engine support
wpa_supplicant -h 2>&1 | grep -i pkcs || echo "pkcs11 not built in"

# 2. Check for a TPM device node
ls -l /dev/tpm* /dev/tpmrm* 2>/dev/null || echo "no TPM device present"

# 3. Check for a PKCS#11 module (tpm2-pkcs11, OpenSC, SoftHSM2)
ls -l /usr/lib/pkcs11/*.so /usr/lib/*/pkcs11/*.so 2>/dev/null || echo "no PKCS#11 module present"
```

If any of those checks fails, fall back to a `chmod 600` key file stored under the persistent directory (`/userdata/glkvm-8021x/` or `/etc/kvmd/user/glkvm-8021x/`).

## Example `wpa_supplicant` EAP-TLS Fragment (PKCS#11)

```ini
ctrl_interface=/var/run/wpa_supplicant
pkcs11_engine_path=/usr/lib/engines-3/pkcs11.so
pkcs11_module_path=/usr/lib/pkcs11/libtpm2_pkcs11.so

network={
    ssid="eduroam"
    key_mgmt=WPA-EAP
    eap=TLS
    identity="device@example.edu"
    ca_cert="/etc/ssl/certs/ca-certificates.crt"
    domain_suffix_match="radius.example.edu"
    client_cert="pkcs11:token=glkvm;object=client-cert;type=cert"
    private_key="pkcs11:token=glkvm;object=client-key;type=private"
    private_key_passwd=""
}
```

## Security Notes
- Prefer hardware-backed keys (`tpm2-pkcs11`) over disk keyfiles whenever available.
- Never commit `pin=` values, keyfiles, or certificates to git; set `chmod 600` on any config containing secrets.
- Verify `apply.sh` fail-fast behavior before deploying to a remote device without wired fallback.
