<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-shortcodes.php
 * DOES: Provides [weam_calculator] and [weam_lead_form type="pilot|book-call"] so editors can
 *       place them in any page.
 * HOLDS: Two shortcode callbacks that render the same markup as the theme template parts.
 */
defined('ABSPATH') || exit;

class Weam_Shortcodes {
    public static function init(): void {
        add_shortcode('weam_calculator', [__CLASS__, 'calculator']);
        add_shortcode('weam_lead_form', [__CLASS__, 'lead_form']);
    }

    public static function calculator(): string {
        ob_start();
        get_template_part('template-parts/section-calculator');
        return ob_get_clean();
    }

    public static function lead_form($atts): string {
        $a = shortcode_atts(['type' => 'book-call'], $atts);
        $kind = $a['type'] === 'pilot' ? 'pilot' : 'book-call';
        ob_start();
        get_template_part('template-parts/form-lead', null, ['kind' => $kind]);
        return ob_get_clean();
    }
}
