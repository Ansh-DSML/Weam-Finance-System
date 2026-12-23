<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/logo-helper.php
 * DOES: Finds which tool and company logo files really exist, so templates show a real logo only when the file is there
 *       and a text label otherwise (no broken-image requests).
 * HOLDS: weam_scan_logos($dir) (pure: slug => file name, svg before png before webp before avif), weam_logo_map($group) (one directory scan per
 *       request), weam_logo_url($group,$slug) -> URL (with ?ver=<file modification time>) or null.
 */
defined('ABSPATH') || exit;

/** @return array<string,string> slug => file name for every logo in $dir; svg wins over png over webp. */
function weam_scan_logos(string $dir): array {
    $found = [];
    foreach (['avif', 'webp', 'png', 'svg'] as $ext) {    // later extensions overwrite earlier ones, so svg ends up preferred
        foreach (glob(rtrim($dir, '/\\') . "/*.{$ext}") ?: [] as $path) {
            $found[basename($path, ".{$ext}")] = basename($path);
        }
    }
    ksort($found);
    return $found;
}

/** @return array<string,string> */
function weam_logo_map(string $group): array {
    static $cache = [];
    $group = in_array($group, ['tools', 'company'], true) ? $group : 'tools';
    return $cache[$group] ??= weam_scan_logos(get_theme_file_path("assets/logos/{$group}"));
}

function weam_logo_url(string $group, string $slug): ?string {
    $group = in_array($group, ['tools', 'company'], true) ? $group : 'tools';
    $file  = weam_logo_map($group)[sanitize_title($slug)] ?? null;
    if (!$file) {
        return null;
    }
    $rel  = "assets/logos/{$group}/{$file}";
    $path = get_theme_file_path($rel);
    // The gateway caches files for 30 days as immutable, so a logo's address must change when the file does (same rule as weam_asset_ver). It also means a browser
    // that once kept a missing-file answer for the old address asks again for the new one.
    return get_theme_file_uri($rel) . (is_readable($path) ? '?ver=' . filemtime($path) : '');
}
