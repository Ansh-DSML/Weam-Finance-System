<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-leak-strip.php
 * DOES: Home section 3, on the yellow band: why the gap costs money, told as three plain questions a finance lead cannot answer today. There is no figure and no calculation here on purpose.
 * HOLDS: The heading, one sentence, and the three questions from weam_leak_questions() in big type. Nothing here repeats the match or the owner steps shown further down: those are the answers.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--yellow" id="leak" data-slab><div class="wrap">
  <div class="sec__head" data-lag>
    <h2>The gap nobody checks is the one that costs you.</h2>
    <p class="sec__lead">Royalties are paid on a number each franchisee types in. Can you answer these today?</p>
  </div>
  <ul class="qlist">
    <?php foreach (weam_leak_questions() as $q) : ?>
      <li class="qlist__item"><?php echo esc_html($q); ?></li>
    <?php endforeach; ?>
  </ul>
  <p class="more"><a class="go" href="#how">See how we find it</a></p>
</div></section>
