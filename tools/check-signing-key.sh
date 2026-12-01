#!/usr/bin/env bash
# البند 3: هل السر UPDATE_SIGNING_KEY في GitHub موجود وصحيح ويطابق أحد المفاتيح العامة في hsef-extras؟
# يوقّع رسالة تجربة بالسر ويتحقق منها بكود الجهاز نفسه. لا يطبع أي جزء من السر ولا طوله (السجلات علنية).
# يُستعمل في كل بناء (homenas-iso.yml) وفي الفحص السريع (check-signing-key.yml، أقل من دقيقة).
set -e
T="${RUNNER_TEMP:-$(mktemp -d)}"
if [ -z "$UPDATE_SIGNING_KEY" ]; then
  echo "::warning::UPDATE_SIGNING_KEY is not set in GitHub Secrets: published updates will not be signed"
  exit 0
fi
umask 077
printf '%s\n' "$UPDATE_SIGNING_KEY" > "$T/k.pem"
printf 'HOME-ANAB-UPDATE v1\nversion=0\nfile=key-check\nsha256=00' > "$T/m"
if ! openssl pkeyutl -sign -inkey "$T/k.pem" -rawin -in "$T/m" -out "$T/s" 2>/dev/null; then
  rm -f "$T/k.pem"
  WHY="the text is damaged: copy the whole content of home-anab-update-key-1-primary.pem"
  if printf '%s' "$UPDATE_SIGNING_KEY" | grep -Eq '^[[:space:]]*[0-9a-fA-F]{64}[[:space:]]*$'; then
    WHY="this is a PUBLIC key (64 characters): paste the content of the .pem file instead"
  elif printf '%s' "$UPDATE_SIGNING_KEY" | grep -q 'الأساسي\|الاحتياطي'; then
    WHY="these are the two PUBLIC keys: paste the content of home-anab-update-key-1-primary.pem instead"
  elif printf '%s' "$UPDATE_SIGNING_KEY" | grep -q '•'; then
    WHY="the text contains dots (•) instead of the real letters: copy the key from the .pem file, not from a hidden view"
  elif ! printf '%s' "$UPDATE_SIGNING_KEY" | grep -q -- '-----BEGIN PRIVATE KEY-----'; then
    WHY="the first line -----BEGIN PRIVATE KEY----- is missing: this is not the .pem file content"
  elif ! printf '%s' "$UPDATE_SIGNING_KEY" | grep -q -- '-----END PRIVATE KEY-----'; then
    WHY="the last line -----END PRIVATE KEY----- is missing: only part of the file was copied"
  fi
  echo "::error::UPDATE_SIGNING_KEY is not a valid Ed25519 private key: $WHY"
  exit 1
fi
rm -f "$T/k.pem"
printf '{"version": "0", "file": "key-check", "sha256": "00", "sig": "%s"}' "$(base64 -w0 "$T/s")" > "$T/key-check.json"
R=$(HSEF_EXTRAS_FAKE=1 python3 home-nas/appliance/hsef-extras update-sig-check "$T/key-check.json")
echo "$R"
case "$R" in
  *'"ok"'*) echo "::notice::UPDATE_SIGNING_KEY is set and matches a public key in hsef-extras" ;;
  *) echo "::error::UPDATE_SIGNING_KEY does not match the public keys (UPDATE_KEYS) in hsef-extras"; exit 1 ;;
esac
