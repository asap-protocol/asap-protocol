"""Trust validation for SDK consumers.

ASAP_CA_PUBLIC_KEY set: only a manifest that this CA signed is trusted (SEC-003, no network call).
ASAP_CA_PUBLIC_KEY not set: only a self-signed manifest with a valid Ed25519 signature is trusted.
ASAP_CA_PUBLIC_KEY empty: fail closed, because a lost secret must not relax the policy.
"""

from __future__ import annotations

import os

from asap.crypto.models import SignedManifest
from asap.crypto.signing import verify_manifest
from asap.crypto.trust import verify_ca_signature
from asap.crypto.trust_levels import TrustLevel
from asap.errors import SignatureVerificationError


def _get_ca_key_b64() -> str:
    """CA key from env at call time (monkeypatch-safe). Fail closed if not set."""
    key = os.environ.get("ASAP_CA_PUBLIC_KEY")
    if not key:
        raise RuntimeError(
            "ASAP_CA_PUBLIC_KEY is empty or not set. Set it to the base64-encoded CA public key, "
            "or unset it to accept self-signed manifests."
        )
    return key


def __getattr__(name: str) -> str:
    if name == "ASAP_CA_PUBLIC_KEY_B64":
        return _get_ca_key_b64()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def verify_agent_trust(signed_manifest: SignedManifest) -> bool:
    """Check the signature against the CA key, or as self-signed when no CA key is set.

    A self-signed manifest can claim any id: compare ``manifest.id`` with the URN you expect.
    Raises SignatureVerificationError if the manifest is not trusted, and RuntimeError if
    ASAP_CA_PUBLIC_KEY is empty.
    """
    if "ASAP_CA_PUBLIC_KEY" in os.environ:
        return verify_ca_signature(signed_manifest, known_cas=[_get_ca_key_b64()])
    trust_level = signed_manifest.signature.trust_level
    if trust_level != TrustLevel.SELF_SIGNED:
        raise SignatureVerificationError(
            f"Got trust_level={trust_level.value}, expected trust_level=self-signed because "
            "ASAP_CA_PUBLIC_KEY is not set. To accept trust_level=verified, set it to the "
            "base64-encoded CA public key.",
            details={"trust_level": trust_level.value},
        )
    return verify_manifest(signed_manifest)
