<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-schema.php
 * DOES: Prints Organization and WebSite JSON-LD in the page head for search engines and AI
 *       answer engines.
 * HOLDS: One wp_head callback; extend with Product, FAQPage and BreadcrumbList as pages ship.
 */
defined('ABSPATH') || exit;

class Weam_Schema {
    public static function init(): void {
        add_action('wp_head', [__CLASS__, 'org']);
    }

    public static function org(): void {
        $data = [
            '@context' => 'https://schema.org', '@type' => 'Organization',
            'name' => 'Weam', 'url' => home_url('/'),
            'description' => 'Live financial intelligence for multi-location and franchise brands.',
        ];
        echo '<script type="application/ld+json">' . wp_json_encode($data, JSON_UNESCAPED_SLASHES) . '</script>' . "\n";
    }
}
