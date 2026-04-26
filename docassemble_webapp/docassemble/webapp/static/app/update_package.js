var default_branch;
var current_branch_request = null;

function show_branch_error(message) {
  var error_div = $("#gitbranch_error");
  if (error_div.length === 0) {
    $("#gitbranch").closest(".da-form-group").append('<div id="gitbranch_error" class="text-danger mt-1"></div>');
    error_div = $("#gitbranch_error");
  }
  error_div.text(message).show();
}

function hide_branch_error() {
  var error_div = $("#gitbranch_error");
  if (error_div.length > 0) {
    error_div.hide();
  }
}

function clear_branch_options() {
  var elem = $("#gitbranch");
  elem.empty();
  var opt = $("<option></option>");
  opt.attr("value", "").text("Not applicable");
  elem.append(opt);
}

function get_branches() {
  var elem = $("#gitbranch");
  var github_url = $("#giturl").val().trim();
  
  if (current_branch_request) {
    current_branch_request.abort();
    current_branch_request = null;
  }
  
  clear_branch_options();
  hide_branch_error();
  
  if (!github_url) {
    return;
  }
  
  var opt = $("<option></option>");
  opt.attr("value", "").text("Loading branches...");
  elem.empty().append(opt);
  
  current_branch_request = $.get(daGetGitBranches, { url: github_url }, "json")
    .done(function (data) {
      current_branch_request = null;
      clear_branch_options();
      
      if (data.success) {
        var n = data.result.length;
        if (n > 0) {
          var default_to_use = default_branch;
          var to_try = [default_branch, daGithubBranch, "master", "main"];
          outer: for (var j = 0; j < 4; j++) {
            for (var i = 0; i < n; i++) {
              if (data.result[i].name == to_try[j]) {
                default_to_use = to_try[j];
                break outer;
              }
            }
          }
          elem.empty();
          for (var i = 0; i < n; i++) {
            opt = $("<option></option>");
            opt.attr("value", data.result[i].name).text(data.result[i].name);
            if (data.result[i].name == default_to_use) {
              opt.prop("selected", true);
            }
            $(elem).append(opt);
          }
        } else {
          var empty_opt = $("<option></option>");
          empty_opt.attr("value", "").text("No branches found");
          elem.empty().append(empty_opt);
        }
      } else {
        var error_msg = data.reason || "Failed to load branches";
        show_branch_error("Error loading branches: " + error_msg);
      }
    })
    .fail(function (jqXHR, textStatus, errorThrown) {
      current_branch_request = null;
      if (textStatus === "abort") {
        return;
      }
      clear_branch_options();
      var error_msg = "Network error";
      if (errorThrown) {
        error_msg = errorThrown;
      } else if (jqXHR.status && jqXHR.status !== 0) {
        error_msg = "Server error (" + jqXHR.status + ")";
      }
      show_branch_error("Failed to load branches: " + error_msg);
    });
}

document.addEventListener("DOMContentLoaded", function () {
  $(document).ready(function () {
    default_branch = daDefaultBranch;
    get_branches();
    $("#giturl").on("change", get_branches);
    $("#zipfile").on("change", function () {
      var fileName = $(this).val();
      fileName = fileName.replace(/.*\\/, "");
      fileName = fileName.replace(/.*\//, "");
      $(this).next(".custom-file-label").html(fileName);
    });
  });
});
