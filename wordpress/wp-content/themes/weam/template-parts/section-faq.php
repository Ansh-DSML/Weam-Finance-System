<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-faq.php
 * DOES: Home section 9: the FAQ, also emitted as FAQPage JSON-LD for search and AI answer
 *       engines.
 * HOLDS: Accordion built from weam_faq() and a matching JSON-LD script tag.
 */
defined('ABSPATH') || exit;
$faq = weam_faq();
$ld = ['@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(function ($q) {
    return ['@type' => 'Question', 'name' => $q[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $q[1]]];
}, $faq)];
?>
<section class="sec sec--white faq" id="faq"><div class="wrap">
  <h2>Questions finance leaders ask</h2>
  <?php foreach ($faq as $q) : ?><details><summary><?php echo esc_html($q[0]); ?></summary><p><?php echo esc_html($q[1]); ?></p></details><?php endforeach; ?>
</div></section>
<script type="application/ld+json"><?php echo wp_json_encode($ld, JSON_UNESCAPED_SLASHES); ?></script>
