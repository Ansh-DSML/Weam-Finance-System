<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/logo-helper.php
 * DOES: Finds a tool or company logo file by slug so templates can show the real logo and fall
 *       back to a text label.
 * HOLDS: weam_logo_url($group,$slug) which checks
 *       assets/logos/{tools|company}/{slug}.{svg,png,webp} and returns a URL or null.
 */
defined('ABSPATH') || exit;

function weam_logo_url(string $group, string $slug): ?string {
    $group = in_array($group, ['tools', 'company'], true) ? $group : 'tools';
    $slug  = sanitize_title($slug);
    foreach (['svg', 'png', 'webp'] as $ext) {
        $rel = "assets/logos/{$group}/{$slug}.{$ext}";
        if (file_exists(get_theme_file_path($rel))) {
            return get_theme_file_uri($rel);
        }
    }
    return null;
}
