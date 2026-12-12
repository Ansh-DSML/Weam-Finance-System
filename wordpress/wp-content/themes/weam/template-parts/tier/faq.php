<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/faq.php
 * DOES: Questions specific to this tier, as an accordion, also emitted as FAQPage JSON-LD.
 * HOLDS: Questions from weam_tier_faq(). The general questions live on the home page.
 */
defined('ABSPATH') || exit;
$faq = weam_tier_faq($args['tier']);
$ld = ['@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(fn($q) => ['@type' => 'Question', 'name' => $q[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $q[1]]], $faq)];
?>
<section class="sec sec--white faq" id="faq"><div class="wrap">
  <div class="sec__head"><div><div class="sec__eyebrow">Questions</div><h2>Asked about this path.</h2></div><p>More general questions are on the <a class="text-link" href="<?php echo esc_url(home_url('/#faq')); ?>">home page</a>.</p></div>
  <?php foreach ($faq as $q) : ?><details><summary><?php echo esc_html($q[0]); ?></summary><p><?php echo esc_html($q[1]); ?></p></details><?php endforeach; ?>
</div></section>
<script type="application/ld+json"><?php echo wp_json_encode($ld, JSON_UNESCAPED_SLASHES); ?></script>
