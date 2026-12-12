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
$d = weam_page_data('book-a-call'); ?>
<section class="sec sec--white"><div class="wrap">
  <h1 class="page-title"><?php echo esc_html($d['h1']); ?></h1>
  <p class="sec__lead"><?php echo esc_html($d['lede']); ?></p>
  <?php if (!empty($d['answer'])) : ?><p class="answer"><?php echo esc_html($d['answer']); ?></p><?php endif; ?>
  <div class="prose page-block"><?php weam_render_blocks($d['blocks']); ?></div>
  <h2 id="call-form" class="page-block">Tell us about your brand</h2>
  <div class="page-block"><?php get_template_part('template-parts/form-lead', null, ['kind' => 'book-call']); ?></div>
</div></section>
<?php if ($booking) : ?>
<section class="sec sec--butter" id="schedule"><div class="wrap">
  <h2>Prefer to choose a time now?</h2>
  <iframe class="booking" src="<?php echo esc_url($booking); ?>" title="Choose a time for a call" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" sandbox="allow-scripts allow-forms allow-same-origin allow-popups"></iframe>
  <p><a href="<?php echo esc_url($booking); ?>" rel="noopener" target="_blank">Open the scheduling page in a new tab<span class="sr-only"> (opens in a new tab)</span></a></p>
</div></section>
<?php endif; ?>
<?php get_footer();
