<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-assistant.php
 * DOES: The Ask FinanceOS widget (Task 8.1), shown inside the AI CFO assistant product page while Settings > Weam has it switched on.
 * HOLDS: Heading, the label "Demo data. Not your numbers.", a notice not to type personal data, six suggested questions, the conversation log (a polite live region), and the
 *       question form. All behaviour is in assets/js/assistant.js; without JavaScript a plain note says what it is.
 */
defined('ABSPATH') || exit;
$suggested = ['Which units reported below their deposits?', 'Which unit has the biggest shortfall?', 'What is the total royalty shortfall?', 'Which region has the largest gap?', 'Tell me about Unit 042', 'Which units need review?'];
?>
<section class="sec sec--blush pp__block" id="ask" data-weam-assistant aria-labelledby="ask-h"><div class="wrap">
  <div class="sec__eyebrow">Ask FinanceOS</div>
  <h2 id="ask-h">Ask a question about the demo data</h2>
  <p class="ask__label" data-legal="examples"><strong>Demo data. Not your numbers.</strong> Six fictional franchise units. Please do not type personal or customer details. Your questions are not stored.</p>
  <div class="ask__suggest" role="group" aria-label="Suggested questions">
    <?php foreach ($suggested as $q) : ?><button type="button" class="ask__chip" data-ask-q="<?php echo esc_attr($q); ?>"><?php echo esc_html($q); ?></button><?php endforeach; ?>
  </div>
  <div class="ask__log" role="log" aria-live="polite" aria-relevant="additions" aria-label="Conversation" tabindex="0" data-ask-log></div>
  <p class="ask__status" role="status" aria-live="polite" data-ask-status></p>
  <form class="ask__form" data-ask-form novalidate>
    <label for="ask-q">Your question</label>
    <div class="ask__row">
      <input id="ask-q" name="question" type="text" maxlength="500" autocomplete="off" aria-describedby="ask-hint" placeholder="For example: which unit has the biggest shortfall?">
      <button type="submit" class="ask__send">Ask</button>
    </div>
    <p class="ask__hint" id="ask-hint">3 to 500 characters.</p>
  </form>
  <noscript><p class="ask__hint">Ask FinanceOS needs JavaScript. Example: Unit 120 has the biggest royalty shortfall in the demo data, $492.00 at 6%.</p></noscript>
</div></section>
