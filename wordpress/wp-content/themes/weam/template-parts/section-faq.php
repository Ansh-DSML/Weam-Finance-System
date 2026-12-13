<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-faq.php
 * DOES: Home section 11: the FAQ in topical groups, also emitted as FAQPage JSON-LD for search and AI answer engines.
 * HOLDS: Group chips (shown by motion.js, which only hides and shows groups), one details accordion per question (every answer is in the page with no script),
 *       a "300+ other capabilities" line, and a JSON-LD script with exactly the questions that are visible.
 */
defined('ABSPATH') || exit;
$faq = weam_faq();
$ld = ['@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($q) {
    return ['@type' => 'Question', 'name' => $q[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $q[1]]];
}, $faq)];
$groups = weam_faq_groups($faq);
?>
<section class="sec sec--paper faq" id="faq"><div class="wrap">
  <div class="sec__head" data-lag>
    <h2>Questions finance leaders ask</h2>
    <p class="sec__lead"><?php echo (int) count($faq); ?> straight answers, including what we do not do.</p>
  </div>
  <div class="faq__tools chips" data-faq-tools hidden>
    <button type="button" aria-pressed="true" data-faq-filter="all">All</button>
    <?php foreach (array_keys($groups) as $g) : ?><button type="button" aria-pressed="false" data-faq-filter="<?php echo esc_attr(sanitize_title($g)); ?>"><?php echo esc_html($g); ?></button><?php endforeach; ?>
  </div>
  <?php foreach ($groups as $g => $items) : ?>
    <div class="faq__group" data-faq-group="<?php echo esc_attr(sanitize_title($g)); ?>">
      <h3><?php echo esc_html($g); ?></h3>
      <?php foreach ($items as $q) : ?><details><summary><?php echo esc_html($q[0]); ?></summary><p><?php echo esc_html($q[1]); ?></p></details><?php endforeach; ?>
    </div>
  <?php endforeach; ?>
  <div class="faq__more">
    <p>Our catalogue lists <b><?php echo (int) weam_catalogue_floor(); ?>+</b> other capabilities across 23 modules. These answers cover what is asked most. Ask us about the rest.</p>
    <?php weam_cta('book', 'faq'); ?>
  </div>
</div></section>
<script type="application/ld+json"><?php echo wp_json_encode($ld, JSON_UNESCAPED_SLASHES); ?></script>
