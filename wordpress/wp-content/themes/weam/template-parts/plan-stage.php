<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/plan-stage.php
 * DOES: The animated picture beside the headline on each plan page. Up to 100 locations ("desk"): one screen, one owner. Five locations are checked one after another, four match, one shows a short deposit, a cursor travels
 *       to Approve, presses it, and the gap clears. Over 100 locations ("grid"): every location is a tile on one screen, a beam sweeps across and checks them all, three gaps light up, and each one is handed to a named owner.
 * HOLDS: Finished markup. It is printed in its final frame (every row is-ok, the button approved, every tile checked) and stage.js replays the story, over and over while it is on screen, by taking those classes off and
 *       putting them back one step at a time; stage.css turns each change into a transition. Without script, with reduced motion or in the lite mode the final frame is all there is. Shapes and short words only: no number about a customer, no percent, no money (docs/CLAIMS_REGISTER.md row 43).
 *       The whole figure is one image for assistive technology (role="img" and a sentence); the inside is hidden from it.
 */
defined('ABSPATH') || exit;
$kind = (string) ($args['kind'] ?? '');
if ($kind === 'small') :
    $rows = [['a', 'Location A'], ['b', 'Location B'], ['c', 'Location C'], ['d', 'Location D'], ['e', 'Location E']]; ?>
<figure class="stage stage--desk" data-stage="desk" role="img" aria-label="An animation. One screen lists five locations and checks them one after another. Four match. One shows a deposit that is short. The owner presses Approve and the gap clears. Nothing posts until a person approves.">
  <div class="stage__back" aria-hidden="true"><i></i><i></i></div>
  <div class="dsk" aria-hidden="true">
    <div class="dsk__bar">
      <span class="dsk__title">Your locations</span>
      <span class="dsk__count"><span class="dsk__win"><span class="dsk__ctr"><i>0</i><i>1</i><i>2</i><i>3</i><i>4</i><i>5</i></span></span> of 5 matched</span>
    </div>
    <div class="dsk__prog"><i></i></div>
    <ul class="dsk__rows">
      <?php foreach ($rows as [$k, $name]) : ?>
        <li class="dsk__row dsk__row--<?php echo esc_attr($k); ?> is-ok">
          <span class="dsk__ic"><i class="ic-ring"></i><?php echo $k === 'c' ? '<i class="ic-bad"></i>' : ''; ?><i class="ic-ok"></i></span>
          <span class="dsk__mid">
            <span class="dsk__nm"><?php echo esc_html($name); ?></span>
            <?php if ($k === 'c') : ?>
              <span class="dsk__bw"><span class="dsk__bars">
                <span class="dsk__bar2"><em>Reported</em><span><i></i></span></span>
                <span class="dsk__bar2"><em>Deposited</em><span><i></i></span></span>
              </span></span>
            <?php endif; ?>
          </span>
          <span class="dsk__st">
            <em class="st-p">Checking</em>
            <?php echo $k === 'c' ? '<em class="st-bad">Deposit short</em>' : ''; ?>
            <em class="st-ok"><?php echo $k === 'c' ? 'Approved' : 'Matched'; ?></em>
          </span>
        </li>
      <?php endforeach; ?>
    </ul>
    <div class="dsk__foot">
      <span class="dsk__who">Nothing posts until you approve.</span>
      <span class="dsk__btn is-ok"><em class="t-1">Approve</em><em class="t-2">Approved</em><svg class="dsk__cur" viewBox="0 0 24 24" focusable="false"><path d="M5 3l13 8.5-6 1.6 3.6 6.4-3 1.7-3.6-6.4L5 20z"/></svg></span>
    </div>
  </div>
</figure>
<?php elseif ($kind === 'large') :
    $flag = [10 => true, 21 => true, 38 => true]; ?>
<figure class="stage stage--grid" data-stage="grid" role="img" aria-label="An animation. Every location is a tile on one screen. A beam sweeps across and checks them all. Three gaps light up, and each one is handed to a named owner until every location is clear.">
  <div class="stage__back" aria-hidden="true"><i></i><i></i></div>
  <div class="gd" aria-hidden="true">
    <div class="gd__bar">
      <span class="gd__title">Every location</span>
      <span class="gd__state"><em class="s-scan">Checking</em><em class="s-gaps">Three gaps found</em><em class="s-own">Every gap owned</em></span>
    </div>
    <div class="gd__field">
      <?php for ($i = 0; $i < 40; $i++) : $isf = isset($flag[$i]); ?>
        <i class="gt<?php echo $isf ? ' gt--f' : ''; ?>"></i>
      <?php endfor; ?>
      <span class="gd__beam"></span>
    </div>
    <div class="gd__call">
      <p class="gd__msg"><b>Unit 214</b><span>Deposit short</span><u>Finance lead</u></p>
      <p class="gd__msg"><b>Unit 087</b><span>Reported low</span><u>Data lead</u></p>
      <p class="gd__msg"><b>Unit 331</b><span>Unbilled jobs</span><u>Regional ops</u></p>
    </div>
  </div>
</figure>
<?php endif;
