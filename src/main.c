/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 13:55:55 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/18 05:40:05 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

int	main(int argc, char **argv)
{
	t_stack	stack_a;
	t_stack	stack_b;

	ft_stack_init(&stack_a);
	ft_stack_init(&stack_b);
	if (argc == 1)
		return (0);
	if (!ft_parse_args(argc, argv, &stack_a))
		return (1);
	ft_index_stack(&stack_a);
	if (!ft_stack_is_sorted(&stack_a))
		radix_sort(&stack_a, &stack_b);
	ft_stack_clear(&stack_a);
	ft_stack_clear(&stack_b);
	return (0);
}
