<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-book-call.php
 * DOES: Page template for /book-a-call/: short pitch, what to expect, the book-call lead form and, when a booking link is configured, the scheduling page.
 * HOLDS: Headline, get_template_part for template-parts/form-lead.php with kind=book-call, and an optional https scheduling embed (WEAM_BOOKING_URL).
 */
/* Template Name: Book a call */
defined('ABSPATH') || exit;
get_header();
$booking = weam_booking_url();
$d = weam_page_data('book-a-call');
get_template_part('template-parts/page-hero', null, [
    'crumbs' => [['Home', home_url('/')], ['Book a call', '']], 'eyebrow' => 'Book a call', 'h1' => (string) $d['h1'], 'lede' => (string) $d['lede'], 'answer' => (string) ($d['answer'] ?? ''),
    'aside' => ['title' => 'On the call', 'items' => [
        ['Your brand', 'Locations, systems and how your franchise agreement charges royalties', ''],
        ['Your stack', 'How FinanceOS would connect, shown on demo data', ''],
        ['Your first step', 'A recommendation. No obligation.', ''],
    ]],
]); ?>
<section class="sec sec--white"><div class="wrap split">
  <div class="split__copy">
    <div class="sec__eyebrow">Before the call</div>
    <div class="prose page-block"><?php weam_render_blocks($d['blocks']); ?></div>
  </div>
  <div class="split__form" id="call-form">
    <div class="sec__eyebrow">Tell us about your brand</div>
    <h2 id="call-form-title" class="split__title">Request a time</h2>
    <?php get_template_part('template-parts/form-lead', null, ['kind' => 'book-call']); ?>
  </div>
</div></section>
<?php if ($booking) : ?>
<section class="sec sec--blush" id="schedule"><div class="wrap">
  <div class="sec__eyebrow">Skip the email</div>
  <h2>Prefer to choose a time now?</h2>
  <iframe class="booking" src="<?php echo esc_url($booking); ?>" title="Choose a time for a call" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" sandbox="allow-scripts allow-forms allow-same-origin allow-popups"></iframe>
  <p><a class="text-link" href="<?php echo esc_url($booking); ?>" rel="noopener" target="_blank">Open the scheduling page in a new tab<span class="sr-only"> (opens in a new tab)</span></a></p>
</div></section>
<?php endif;
get_template_part('template-parts/section-faq');
get_footer();
