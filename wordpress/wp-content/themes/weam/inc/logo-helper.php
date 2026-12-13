<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/logo-helper.php
 * DOES: Finds which tool and company logo files really exist, so templates show a real logo only when the file is there
 *       and a text label otherwise (no broken-image requests).
 * HOLDS: weam_scan_logos($dir) (pure: slug => file name, svg before png before webp before avif), weam_logo_map($group) (one directory scan per
 *       request), weam_logo_url($group,$slug) -> URL or null.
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
    return $file ? get_theme_file_uri("assets/logos/{$group}/{$file}") : null;
}
