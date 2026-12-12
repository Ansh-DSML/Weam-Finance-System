<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-rest-proxy.php
 * DOES: Server-side path for lead forms: a WordPress REST route that signs the request with HMAC and forwards it to the lead service's signed route.
 * HOLDS: POST /wp-json/weam/v1/lead/{kind}. The signature covers the exact body bytes that are sent (timestamp + "." + body, HMAC-SHA256), the lead service
 *       checks it with weam_common.security.verify_signature (5 minute window). It refuses to run without a secret (an empty key would sign anything), caps
 *       the body at 20 KB, and passes the lead service's answer (including field errors) straight back. The browser normally posts to /api/v1/leads/ directly;
 *       this route is for server-side callers and form handlers that cannot reach the API from the browser.
 */
defined('ABSPATH') || exit;

class Weam_REST_Proxy {
    const MAX_BODY = 20480;

    public static function init(): void {
        add_action('rest_api_init', function () {
            register_rest_route('weam/v1', '/lead/(?P<kind>book-call|pilot)', [
                'methods' => 'POST', 'callback' => [__CLASS__, 'lead'], 'permission_callback' => '__return_true',
            ]);
        });
    }

    /** Headers the lead service verifies. Same algorithm as weam_common.security.sign(). */
    public static function sign(string $body, ?string $secret = null, ?int $now = null): array {
        $secret = $secret ?? (string) Weam_Settings::get('hmac_secret');
        $ts  = (string) ($now ?? time());
        $sig = hash_hmac('sha256', $ts . '.' . $body, $secret);
        return ['X-Weam-Timestamp' => $ts, 'X-Weam-Signature' => $sig];
    }

    public static function lead(WP_REST_Request $req) {
        if ((string) Weam_Settings::get('hmac_secret') === '') {
            return new WP_Error('weam_not_configured', 'Lead forwarding is not configured', ['status' => 503]);
        }
        $body = $req->get_body();                                           // forward the visitor's JSON byte for byte: that is what gets signed
        if ($body === '' || strlen($body) > self::MAX_BODY || !is_array(json_decode($body, true))) {
            return new WP_Error('weam_bad_request', 'Send a JSON object of at most 20 KB', ['status' => 400]);
        }
        $url = rtrim((string) Weam_Settings::get('gateway_url', 'http://gateway'), '/') . '/api/v1/leads/signed/' . $req['kind'];
        $res = wp_remote_post($url, [
            'timeout' => 8,
            'headers' => array_merge(['Content-Type' => 'application/json'], self::sign($body)),
            'body'    => $body,
        ]);
        if (is_wp_error($res)) {
            return new WP_Error('weam_upstream', 'Service unavailable', ['status' => 502]);
        }
        $data = json_decode(wp_remote_retrieve_body($res), true);
        return new WP_REST_Response(is_array($data) ? $data : ['detail' => 'Unexpected answer'], wp_remote_retrieve_response_code($res));
    }
}
