<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/template-tags.php
 * DOES: Small helpers that print the two site-wide calls to action so labels and URLs live in
 *       exactly one place.
 * HOLDS: weam_cta_url(), weam_cta('book'|'pilot', $where), weam_ctas($where), weam_booking_url() (the scheduling link, empty unless a valid https URL is set)
 *       and weam_slot() (an image space: the picture when its file exists in assets/img/slots/, otherwise a coded drawing (slot-art.php) or a finished placeholder panel, with the box already reserved).
 */
defined('ABSPATH') || exit;

function weam_cta_url(string $which): string {
    return $which === 'pilot' ? home_url('/request-a-pilot/') : home_url('/book-a-call/');
}

/** The weam mark in the wordmark: the owner's logo file when logos/company/weam.* exists (shown by <img>, so it stays the owner's artwork), otherwise the plain word. */
function weam_brand_mark(): string {
    $url = weam_logo_url('company', 'weam');
    return $url
        ? '<img class="brand__logo" src="' . esc_url($url) . '" alt="" width="104" height="30">'
        : '<span class="brand__w">weam</span>';
}

/** Print one of the only two CTAs. $where is a tracking label (hero, nav, calc, footer...). */
function weam_cta(string $which, string $where = '', string $extra_class = ''): void {
    $label = $which === 'pilot' ? 'Request a pilot' : 'Book a call';
    $cls   = $which === 'pilot' ? 'btn--pilot' : 'btn--book';
    printf(
        '<a class="btn %1$s %2$s" href="%3$s" data-cta="%4$s" data-where="%5$s">%6$s</a>',
        esc_attr($cls), esc_attr($extra_class), esc_url(weam_cta_url($which)), esc_attr($which), esc_attr($where), esc_html($label)
    );
}

function weam_ctas(string $where = '', string $extra_class = ''): void {
    weam_cta('book', $where, $extra_class);
    weam_cta('pilot', $where, $extra_class);
}

/** The scheduling tool link (WEAM_BOOKING_URL, or Settings > Weam). Only https links are used; anything else means "no booking link". */
function weam_booking_url(): string {
    $url = class_exists('Weam_Settings') ? (string) Weam_Settings::get('booking_url') : (string) getenv('WEAM_BOOKING_URL');
    $url = esc_url_raw(trim($url), ['https']);
    return $url;
}

/**
 * An image space. The box (aspect ratio, width and height) is always reserved, so adding the picture later never moves the page. When assets/img/slots/<file> exists it is shown;
 * otherwise a finished abstract panel is shown and, for signed-in editors only, a small tag names the file to add. $shape: wide (16:10), scene (3:2), card (4:3), square, or '' for the 4:5 portrait.
 * The slots, their sizes and the motion each should use are listed in docs/IMAGE_SLOTS.md.
 */
function weam_slot(string $file, string $alt, string $shape = '', int $w = 800, int $h = 1000, string $extra = ''): void {
    $rel  = 'img/slots/' . ltrim($file, '/');
    $path = get_template_directory() . '/assets/' . $rel;
    $cls  = 'slot' . ($shape !== '' ? ' slot--' . $shape : '') . ($extra !== '' ? ' ' . $extra : '');
    echo '<figure class="' . esc_attr($cls) . '" data-slot="' . esc_attr($file) . '">';
    if (is_readable($path)) {
        printf('<img src="%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async">', esc_url(get_template_directory_uri() . '/assets/' . $rel), esc_attr($alt), $w, $h);
    } else {
        $art = ['plan-large-scene.jpg' => 'grid', 'plan-small-scene.jpg' => 'desk'][$file] ?? '';
        if ($art !== '') {
            get_template_part('template-parts/slot-art', null, ['kind' => $art]);        // a drawn picture until a real file arrives
        } else {
            echo '<span class="slot__ph" aria-hidden="true"></span>';
        }
        if (current_user_can('edit_pages')) {
            echo '<figcaption class="slot__tag">Add ' . esc_html($file) . '</figcaption>';
        }
    }
    echo '</figure>';
}

/**
 * The drawing inside each stop of the pilot journey (section-pilot-path.php), as the inner markup of a 24 by 24 SVG: a link, a clock running back, three lines becoming one, a finished report.
 * Fixed shapes only, never visitor input, so it is safe to print as it is.
 */
function weam_route_glyph(int $i): string {
    $g = [
        '<rect x="2.5" y="8" width="11" height="8" rx="4"/><rect x="10.5" y="8" width="11" height="8" rx="4"/>',
        '<path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v4.5h4.5"/><path d="M12 8v4.2l3 1.8"/>',
        '<path d="M3 5h5l7 7M3 12h12M3 19h5l7-7"/><path d="M15 12h6"/>',
        '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6"/><path d="M9 16.2l2 2 4-4"/>',
    ];
    return $g[$i] ?? '';
}
