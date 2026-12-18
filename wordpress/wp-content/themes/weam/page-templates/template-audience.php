<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-audience.php
 * DOES: Page template for the two plan pages (/solutions/up-to-100-locations/ and /solutions/over-100-locations/). Each page is its own funnel: the hook, then the problem, the fix and the result as three
 *       animated scenes (a different set of scenes on each page), then how it starts, what is included, the questions asked at that size, and the close.
 * HOLDS: All words come from weam_page_data($slug) (h1, lede, answer, pain, gets, result, steps, includes, faq, other); the scenes are template-parts/plan-scenes-small.php and plan-scenes-large.php and
 *       take their numbers from inc/plan-data.php. The hook band is a plan tag, the headline (one span per word, so it lands word by word after a held beat), the sentence, the answer and two CTAs, with the animated
 *       stage (template-parts/plan-stage.php) beside it; two CTAs again at the close. Includes the plan page's own FAQPage JSON-LD (only the questions printed on the page). A page that uses this template under another slug gets the plain problem and fix columns instead of the scenes.
 */
/* Template Name: Plan by size */
defined('ABSPATH') || exit;
$slug = (string) get_post_field('post_name', get_queried_object_id());
$d = weam_page_data($slug);
$variant = ['up-to-100-locations' => 'small', 'over-100-locations' => 'large'][$slug] ?? '';
$tone = $variant === 'small' ? ['white', 'deep'] : ['white', 'cream'];          // the how-it-starts band and the what-is-included band: different on each page
$ld = ['@context' => 'https://schema.org', '@type' => 'FAQPage', 'mainEntity' => array_map(static fn ($q) => ['@type' => 'Question', 'name' => $q[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $q[1]]], $d['faq'] ?? [])];
get_header(); ?>
<section class="sec sec--ink aud aud--<?php echo esc_attr($variant !== '' ? $variant : 'plain'); ?>"><div class="wrap aud__grid">
  <div class="aud__copy">
    <nav class="crumbs" aria-label="Breadcrumb"><ol>
      <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
      <li><a href="<?php echo esc_url(home_url('/solutions/')); ?>">Plans by size</a></li>
      <li><span aria-current="page"><?php echo esc_html(get_the_title()); ?></span></li>
    </ol></nav>
    <?php if ($variant !== '') : ?><p class="aud__tag"><?php echo esc_html($variant === 'small' ? 'Up to 100 locations' : 'Over 100 locations'); ?></p><?php endif; ?>
    <h1><?php echo weam_words((string) ($d['h1'] ?? get_the_title())); // phpcs:ignore WordPress.Security.EscapeOutput -- weam_words() escapes each word ?></h1>
    <p class="sec__lead"><?php echo esc_html($d['lede'] ?? ''); ?></p>
    <?php if (!empty($d['answer'])) : ?><p class="answer"><?php echo esc_html($d['answer']); ?></p><?php endif; ?>
    <p class="ctas ctas--start"><?php weam_ctas('plan-hero'); ?></p>
  </div>
  <div class="aud__stage"><?php
    if ($variant !== '') { get_template_part('template-parts/plan-stage', null, ['kind' => $variant]); }
    else { weam_slot((string) ($d['slot'] ?? 'plan-scene.jpg'), (string) ($d['slot_alt'] ?? ''), 'scene', 1200, 800, 'slot--framed'); }
  ?></div>
</div></section>

<?php if ($variant !== '') :
    get_template_part('template-parts/plan-scenes', $variant, ['d' => $d]);
else : ?>
<section class="sec sec--paper"><div class="wrap split">
  <div>
    <h2><?php echo esc_html($d['pain_h'] ?? ''); ?></h2>
    <ul class="ledger ledger--plain">
      <?php foreach ($d['pain'] ?? [] as $line) : ?><li><?php echo esc_html($line); ?></li><?php endforeach; ?>
    </ul>
  </div>
  <div>
    <h2><?php echo esc_html($d['gets_h'] ?? ''); ?></h2>
    <ul class="ledger">
      <?php foreach ($d['gets'] ?? [] as [$h, $x]) : ?><li><b><?php echo esc_html($h); ?></b><span><?php echo esc_html($x); ?></span></li><?php endforeach; ?>
    </ul>
  </div>
</div></section>
<?php endif; ?>

<section class="sec sec--<?php echo esc_attr($tone[0]); ?>" id="start"><div class="wrap">
  <div class="sec__head"><h2><?php echo esc_html($d['steps_h'] ?? ''); ?></h2></div>
  <div class="steps steps--3">
    <?php foreach ($d['steps'] ?? [] as [$h, $x]) : ?><div class="step"><h3><?php echo esc_html($h); ?></h3><p><?php echo esc_html($x); ?></p></div><?php endforeach; ?>
  </div>
</div></section>

<section class="sec sec--<?php echo esc_attr($tone[1]); ?>"><div class="wrap">
  <div class="sec__head"><h2><?php echo esc_html($d['includes_h'] ?? ''); ?></h2></div>
  <ul class="checks checks--cols">
    <?php foreach ($d['includes'] ?? [] as $line) : ?><li><?php echo esc_html($line); ?></li><?php endforeach; ?>
  </ul>
</div></section>

<section class="sec sec--paper faq"><div class="wrap">
  <div class="sec__head"><h2>Questions at your size</h2></div>
  <?php foreach ($d['faq'] ?? [] as $q) : ?><details><summary><?php echo esc_html($q[0]); ?></summary><p><?php echo esc_html($q[1]); ?></p></details><?php endforeach; ?>
</div></section>
<script type="application/ld+json"><?php echo wp_json_encode($ld, JSON_UNESCAPED_SLASHES); ?></script>

<section class="sec sec--yellow"><div class="wrap">
  <h2><?php echo esc_html($d['close_h'] ?? ''); ?></h2>
  <p class="sec__lead"><?php echo esc_html($d['close'] ?? ''); ?></p>
  <p class="ctas ctas--start"><?php weam_ctas('plan-close'); ?></p>
  <?php if (!empty($d['other'])) : ?><p class="aud__other"><a class="go" href="<?php echo esc_url(home_url($d['other'][1])); ?>"><?php echo esc_html($d['other'][0]); ?></a></p><?php endif; ?>
</div></section>
<?php get_footer();
