#pragma once
// Any train whose sign shows your destination in your direction counts. A mode of its own,
// so its times, medals and perfect run live on its own shelf and never meet the ordinary ones.
namespace any_train_there {
inline modes::Added mode{modes::Mode{
    .id = "any_train_there",
    .number = 5,
    .order = 50,
    .label = "Any train that goes there",
    .detail = "",
    .color = {0, 147, 60, 255},
}};
inline Idea idea{{.name = "any_train_there", .about = "Any train that goes there counts", .part = true}};
}  // namespace any_train_there
