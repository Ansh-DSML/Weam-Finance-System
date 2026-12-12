<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-security.php
 * DOES: Sends the Content-Security-Policy for the public site (Task 11.1): the browser runs only our own scripts and styles, so a stray injected script has nowhere to run.
 * HOLDS: The policy as one list of directives (policy()), built per request because two parts depend on Settings: the Google Analytics hosts (only when an id is set) and the booking
 *       page host (only when a booking link is set). A mode - off, report (Content-Security-Policy-Report-Only) or enforce - from Settings > Weam or WEAM_CSP_MODE, default enforce.
 *       Never sent to signed-in editors (the admin bar needs inline code), on wp-admin or on the login page. Violations are reported to /csp-report (the gateway answers 204).
 *       Style attributes stay allowed (style-src-attr): the hero places generated shapes with them, a style attribute cannot run code, and scripts stay locked to this site.
 */
defined('ABSPATH') || exit;

class Weam_Security {
    const MODES = ['off' => 'Off', 'report' => 'Report only (log, do not block)', 'enforce' => 'Enforce'];
    const GA_SCRIPT = ['https://www.googletagmanager.com'];
    const GA_CONNECT = ['https://www.google-analytics.com', 'https://*.google-analytics.com', 'https://*.analytics.google.com', 'https://www.googletagmanager.com'];

    public static function init(): void {
        add_action('send_headers', [self::class, 'send'], 20);
    }

    public static function mode(): string {
        $m = (string) Weam_Settings::get('csp_mode', 'enforce');
        return isset(self::MODES[$m]) ? $m : 'enforce';
    }

    /** scheme://host of the booking link, only for https links; '' for anything else (so a mistyped value can never widen the policy). */
    public static function booking_origin(): string {
        $url = (string) Weam_Settings::get('booking_url');
        $p = wp_parse_url($url);
        if (!$p || ($p['scheme'] ?? '') !== 'https' || empty($p['host']) || !preg_match('/^[a-z0-9.-]+$/i', $p['host'])) { return ''; }
        return 'https://' . strtolower($p['host']) . (isset($p['port']) ? ':' . (int) $p['port'] : '');
    }

    public static function policy(): string {
        $ga = preg_match('/^G-[A-Z0-9]{6,14}$/', (string) Weam_Settings::get('ga_measurement_id')) === 1;
        $booking = self::booking_origin();
        $d = [
            "default-src 'self'",
            "script-src 'self'" . ($ga ? ' ' . implode(' ', self::GA_SCRIPT) : ''),
            "style-src 'self'",
            "style-src-attr 'unsafe-inline'",
            "img-src 'self' data:" . ($ga ? ' ' . implode(' ', self::GA_CONNECT) : ''),
            "font-src 'self'",
            "connect-src 'self'" . ($ga ? ' ' . implode(' ', self::GA_CONNECT) : ''),
            'frame-src ' . ($booking !== '' ? $booking : "'none'"),
            "frame-ancestors 'none'",
            "base-uri 'self'",
            "form-action 'self'",
            "object-src 'none'",
            "worker-src 'none'",
            "manifest-src 'self'",
        ];
        if (is_ssl()) { $d[] = 'upgrade-insecure-requests'; }
        $d[] = 'report-uri /csp-report';
        return implode('; ', $d);
    }

    public static function send(): void {
        $mode = self::mode();
        if ($mode === 'off' || is_user_logged_in() || is_preview() || is_customize_preview() || headers_sent()) { return; }
        header(($mode === 'report' ? 'Content-Security-Policy-Report-Only' : 'Content-Security-Policy') . ': ' . self::policy());
    }
}
