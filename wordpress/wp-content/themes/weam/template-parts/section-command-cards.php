<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-command-cards.php
 * DOES: Home section 5 and the /platform/ page: the services as a deck of big postcards (one card in front, the rest behind it as empty outlines) and a last card that says how many other capabilities the catalogue lists.
 * HOLDS: Loops weam_command_cards(). The first three (the lead services: royalty gaps, churn prediction, revenue forecasting) are yellow and lead with a one-line promise; the rest each take another colour of the palette
 *       (light blue, brown, light yellow, deep red, light blue) and lead with their example figure; the catalogue card is brown. Each postcard has the title (no numbers: the services are a set, not a sequence), the module line, a link (to the demo page when one is set,
 *       otherwise to Book a call) and its capabilities on ruled lines. Without script, with reduced motion or on a small screen the postcards simply stack down the page. deck.js turns the stack into
 *       the scroll deck: it sets data-pos on each card and moves the one in front as the visitor scrolls; cards behind show nothing but their outline.
 */
defined('ABSPATH') || exit;
$cards = weam_command_cards();
$n     = count($cards) + 1;                                  // the services and the catalogue card
$tones = ['blue', 'ink', 'sun', 'red', 'blue'];               // the colours of the cards after the three leads, in order (each is high contrast: see sections.css)
$k     = 0;
?>
<section class="sec sec--paper deck" id="platform" data-deck>
  <div class="wrap">
    <div class="sec__head">
      <h2>Three services lead. The rest sit behind them.</h2>
      <p class="sec__lead">Scroll to turn the cards. Open any one to see it work on example data.</p>
    </div>
  </div>
  <div class="deck__track" data-deck-track>
    <div class="deck__pin" data-deck-pin>
      <ol class="deck__stack">
        <?php foreach ($cards as $i => $c) : ?>
          <li class="<?php echo esc_attr('dcard' . ($c['is_lead'] ? ' dcard--lead' : ' dcard--' . $tones[$k++ % count($tones)])); ?>" id="card-<?php echo esc_attr($c['slug']); ?>" data-dcard data-pos="<?php echo (int) min($i, 4); ?>">
            <div class="dcard__head">
              <h3><span class="sr-only">Service <?php echo (int) ($i + 1); ?> of <?php echo (int) $n; ?>: </span><?php echo esc_html($c['title']); ?></h3>
            </div>
            <div class="dcard__body">
              <div class="dcard__lead">
                <p class="dcard__kpi"><?php echo esc_html($c['lead'] !== '' ? $c['lead'] : $c['kpi']); ?></p>
                <p class="dcard__mods"><?php echo esc_html($c['mods']); ?></p>
                <?php if ($c['url']) : ?>
                  <a class="go dcard__link" href="<?php echo esc_url(home_url($c['url'])); ?>">See it work<span class="sr-only"> for <?php echo esc_html($c['title']); ?></span></a>
                <?php else : ?>
                  <a class="go dcard__link" href="<?php echo esc_url(weam_cta_url('book')); ?>">Ask about this<span class="sr-only"> service: <?php echo esc_html($c['title']); ?></span></a>
                <?php endif; ?>
              </div>
              <ul class="dcard__lines"><?php foreach ($c['points'] as $p) : ?><li><?php echo esc_html($p); ?></li><?php endforeach; ?></ul>
            </div>
          </li>
        <?php endforeach; ?>
        <li class="dcard dcard--more" data-dcard data-pos="<?php echo (int) min(count($cards), 4); ?>">
          <div class="dcard__head">
            <h3><span class="sr-only">Service <?php echo (int) $n; ?> of <?php echo (int) $n; ?>: </span>Everything else in the catalogue</h3>
          </div>
          <div class="dcard__body">
            <div class="dcard__lead">
              <p class="dcard__kpi"><?php echo (int) weam_catalogue_floor(); ?>+</p>
              <p class="dcard__mods">other capabilities in our catalogue</p>
              <a class="go dcard__link" href="<?php echo esc_url(weam_cta_url('book')); ?>">Ask about yours</a>
            </div>
            <ul class="dcard__lines">
              <li>Spread over 23 modules and built per brand.</li>
              <li>Tell us the one you need and we say what is ready and what is not.</li>
            </ul>
          </div>
        </li>
      </ol>
      <nav class="deck__nav" aria-label="Choose a service" data-deck-nav hidden>
        <?php foreach ($cards as $i => $c) : ?><button type="button" class="deck__dot" data-to="<?php echo (int) $i; ?>" aria-label="<?php echo esc_attr('Service ' . ($i + 1) . ': ' . $c['title']); ?>"></button><?php endforeach; ?>
        <button type="button" class="deck__dot" data-to="<?php echo (int) count($cards); ?>" aria-label="Everything else in the catalogue"></button>
      </nav>
    </div>
  </div>
  <div class="wrap"><p class="sec__note" data-legal="examples">Figures on the cards are examples from demo data, not customer results. The catalogue is a working draft of what we can build, not a list of live features. The 90 days is a target we aim for, not a measured result.</p></div>
</section>
