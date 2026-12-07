#!/usr/bin/env python3
"""Generate the combined AdGuard DNS subscription."""

import hashlib
import re
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist" / "adguard-dns-full.txt"
HOME = "https://github.com/abclq/home-dns-adblock"
AWA = "https://github.com/TG-Twilight/AWAvenue-Ads-Rule"
AWA_RULES = (
    "https://raw.githubusercontent.com/TG-Twilight/AWAvenue-Ads-Rule/"
    "main/AWAvenue-Ads-Rule.txt"
)
DOMAIN = re.compile(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")
DNSMASQ = re.compile(r"^(?:address|local)=/([^/]+)/$")
ADGUARD = re.compile(r"^\|\|([^|^]+)\^$")
READING_AD = re.compile(
    r"v\d+-(?:bd-daily-|se-daily-|se-sjy-daily-)?reading-ad\.qznovelvod\.com"
)
FORBIDDEN_ROOTS = {
    "zijieapi.com", "snssdk.com", "isnssdk.com", "toutiao.com", "bytedance.com",
    "byteimg.com", "amemv.com", "ixigua.com", "douyin.com", "fqnovel.com",
    "bytefcdn.com", "douyincdn.com", "douyinliving.com",
}


def fetch(url: str) -> str:
    print(f"读取 {url}", flush=True)
    with urlopen(url, timeout=30) as response:
        return response.read().decode("utf-8-sig")


def parse_domains(content: str, rule: re.Pattern | None = None) -> set[str]:
    domains = set()
    for raw in content.splitlines():
        line = raw.split("#", 1)[0].strip()
        if rule is not None:
            match = rule.fullmatch(line)
            if match is None:
                continue
            line = match[1]
        domain = line.lower().rstrip(".")
        if DOMAIN.fullmatch(domain):
            domains.add(domain)
    return domains


def may_block(domain: str, protected: set[str]) -> bool:
    if domain in FORBIDDEN_ROOTS:
        return False
    for allowed in protected:
        # AdGuard's ||domain^ also matches subdomains. Reject parents of
        # protected domains so they cannot indirectly block the allowlist.
        if domain == allowed or allowed.endswith("." + domain):
            return False
        if domain.endswith("." + allowed):
            if allowed != "qznovelvod.com" or not READING_AD.fullmatch(domain):
                return False
    return True


def require_rules(domains: set[str], source: str) -> set[str]:
    if not domains:
        raise ValueError(f"{source} 未解析到有效域名，保留现有规则")
    return domains


def write_rules(domains: set[str]) -> None:
    body = "".join(f"||{domain}^\n" for domain in sorted(domains))
    fingerprint = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
    content = (
        "! Title: AdGuard DNS 全量广告拦截规则\n"
        f"! 规则条数: {len(domains)}\n"
        f"! 规则指纹: {fingerprint}\n"
        f"! 精确规则及白名单来源: {HOME} (MIT, Copyright (c) 2026 abclq)\n"
        f"! 社区规则来源: {AWA} (GPL-3.0)\n"
        "! 生成说明及许可证见本项目 README.md 和 LICENSE。\n"
        "\n"
        + body
    ).encode("utf-8")

    if OUTPUT.exists() and OUTPUT.read_bytes() == content:
        print(f"规则无变化，共 {len(domains)} 条")
        return

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = NamedTemporaryFile(dir=OUTPUT.parent, delete=False)
    path = Path(temporary.name)
    try:
        with temporary:
            temporary.write(content)
        path.chmod(0o644)
        path.replace(OUTPUT)
    finally:
        path.unlink(missing_ok=True)
    print(f"已生成 {OUTPUT.relative_to(ROOT)}，共 {len(domains)} 条")


def main() -> None:
    # Resolve the upstream revision once so its exact rules and allowlist
    # always come from the same commit.
    revision, *_ = subprocess.check_output(
        ["git", "ls-remote", "--exit-code", HOME + ".git", "refs/heads/main"],
        text=True,
        timeout=30,
    ).split()
    config = f"https://raw.githubusercontent.com/abclq/home-dns-adblock/{revision}/config"
    protected = require_rules(parse_domains(fetch(f"{config}/whitelist.txt")), "白名单")
    primary = require_rules(
        parse_domains(fetch(f"{config}/adblock-fq.conf"), DNSMASQ), "精确规则"
    )
    extra = require_rules(
        parse_domains(fetch(f"{config}/adblock-extra.conf"), DNSMASQ), "补充规则"
    )
    template = parse_domains(fetch(f"{config}/dnsmasq.conf.example"), DNSMASQ)
    community = require_rules(parse_domains(fetch(AWA_RULES), ADGUARD), "AWAvenue")

    candidates = primary | extra | template | community
    domains = {domain for domain in candidates if may_block(domain, protected)}
    write_rules(require_rules(domains, "全量规则"))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise SystemExit(f"生成失败：{error}") from error
