<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-faq.php
 * DOES: Home section 9: the FAQ, grouped by topic with filter chips, also emitted as FAQPage JSON-LD for search and AI answer engines.
 * HOLDS: Accordion built from weam_faq() (question, answer, category) and a matching JSON-LD script tag. The chips are buttons that faq.js wires up; without script every question shows.
 */
defined('ABSPATH') || exit;
$faq = weam_faq();
$cats = array_values(array_unique(array_map(fn($q) => $q[2] ?? 'General', $faq)));
$ld = ['@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($q) {
    return ['@type' => 'Question', 'name' => $q[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $q[1]]];
}, $faq)];
?>
<section class="sec sec--white faq" id="faq" data-faq><div class="wrap">
  <div class="sec__head"><div><div class="sec__eyebrow">Questions</div><h2>Questions finance leaders ask</h2></div>
    <p><?php echo count($faq); ?> answers, grouped by topic. Straight about what is and is not promised.</p></div>
  <?php if (count($cats) > 1) : ?>
  <div class="faq__chips" role="group" aria-label="Filter questions by topic" data-faq-chips hidden>
    <button type="button" class="chip-btn" data-faq-cat="" aria-pressed="true">All <b><?php echo count($faq); ?></b></button>
    <?php foreach ($cats as $c) : ?><button type="button" class="chip-btn" data-faq-cat="<?php echo esc_attr($c); ?>" aria-pressed="false"><?php echo esc_html($c); ?> <b><?php echo count(array_filter($faq, fn($q) => ($q[2] ?? 'General') === $c)); ?></b></button><?php endforeach; ?>
  </div>
  <?php endif; ?>
  <div class="faq__list">
  <?php foreach ($faq as $q) : ?><details data-cat="<?php echo esc_attr($q[2] ?? 'General'); ?>"><summary><?php echo esc_html($q[0]); ?></summary><p><?php echo esc_html($q[1]); ?></p><span class="faq__cat"><?php echo esc_html($q[2] ?? 'General'); ?></span></details><?php endforeach; ?>
  </div>
</div></section>
<script type="application/ld+json"><?php echo wp_json_encode($ld, JSON_UNESCAPED_SLASHES); ?></script>
