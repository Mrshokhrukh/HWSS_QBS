document.addEventListener("DOMContentLoaded", function() {
    // Example function to show/hide answer options based on question type
    function adjustAnswerOptions() {
      // Logic to adjust answer options
    }
    
    // Call adjustAnswerOptions when the question type changes
    document.querySelector('#id_question_type').addEventListener('change', adjustAnswerOptions);
  
    // Initial adjustment
    adjustAnswerOptions();
  });
  