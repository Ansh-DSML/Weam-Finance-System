<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-cpt.php
 * DOES: Registers custom post types so marketing content is edited in wp-admin instead of in
 *       PHP files.
 * HOLDS: weam_integration (name, slug, category, sync mode, status), weam_module (the six
 *       command cards), weam_faq, weam_case_study.
 */
defined('ABSPATH') || exit;

class Weam_CPT {
    public static function init(): void {
        add_action('init', [__CLASS__, 'register']);
    }

    public static function register(): void {
        $types = [
            'weam_integration' => ['Integrations', 'integrations', 'admin-plugins'],
            'weam_module'      => ['Command cards', 'platform', 'screenoptions'],
            'weam_faq'         => ['FAQs', 'faq', 'editor-help'],
            'weam_case_study'  => ['Case studies', 'case-studies', 'portfolio'],
        ];
        foreach ($types as $key => [$label, $slug, $icon]) {
            register_post_type($key, [
                'label' => $label, 'public' => true, 'show_in_rest' => true,
                'menu_icon' => "dashicons-$icon", 'has_archive' => $key !== 'weam_faq',
                'rewrite' => ['slug' => $slug], 'supports' => ['title', 'editor', 'excerpt', 'thumbnail', 'custom-fields'],
            ]);
        }
    }
}
